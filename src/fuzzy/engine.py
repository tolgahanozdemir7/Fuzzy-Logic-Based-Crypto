"""
Bulanık Mantık Çıkarım Motoru

Bu modül, bulanık mantık sisteminin ana motorunu içerir.
Giriş değerlerini alır, bulanıklaştırır, kuralları uygular ve 
durulaştırarak kesin kararlar üretir.

Kullanım:
    engine = FuzzyTradingEngine()
    result = engine.evaluate(volatility=35, rsi=28, sentiment=0.4, panic_level=20)
    print(result['decision'])  # "AL"
    print(result['risk'])      # "DÜŞÜK"
"""

import numpy as np
from skfuzzy import control as ctrl
from .variables import FuzzyVariables
from .rules import FuzzyRules


class FuzzyTradingEngine:
    """
    Bulanık mantık tabanlı kripto al/sat karar motoru.
    
    Bu sınıf, tüm bulanık mantık işlemlerini koordine eder:
    1. Giriş değerlerini alır
    2. Bulanıklaştırma (Fuzzification) uygular
    3. Kural tabanını değerlendirir
    4. Durulaştırma (Defuzzification) ile kesin sonuç üretir
    
    Attributes:
        variables: Bulanık değişkenler
        rules: Kural tabanı
        simulation: Çıkarım simülasyonu
    """
    
    # Karar eşik değerleri
    DECISION_THRESHOLDS = {
        'guclu_sat': (0, 20),
        'sat': (20, 40),
        'gozlemle': (40, 60),
        'al': (60, 80),
        'guclu_al': (80, 100)
    }
    
    # Risk eşik değerleri
    RISK_THRESHOLDS = {
        'dusuk': (0, 25),
        'orta': (25, 50),
        'yuksek': (50, 75),
        'cok_yuksek': (75, 100)
    }
    
    # Türkçe etiketler
    DECISION_LABELS = {
        'guclu_sat': 'GÜÇLÜ SAT',
        'sat': 'SAT',
        'gozlemle': 'GÖZLEMLE',
        'al': 'AL',
        'guclu_al': 'GÜÇLÜ AL'
    }
    
    RISK_LABELS = {
        'dusuk': 'DÜŞÜK',
        'orta': 'ORTA',
        'yuksek': 'YÜKSEK',
        'cok_yuksek': 'ÇOK YÜKSEK'
    }
    
    # Emoji göstergeleri
    DECISION_EMOJIS = {
        'guclu_sat': '🔴',
        'sat': '🟠',
        'gozlemle': '🟡',
        'al': '🟢',
        'guclu_al': '💚'
    }
    
    RISK_EMOJIS = {
        'dusuk': '😌',
        'orta': '😐',
        'yuksek': '😰',
        'cok_yuksek': '😱'
    }
    
    def __init__(self):
        """Bulanık mantık motorunu başlatır."""
        self.variables = FuzzyVariables()
        self.fuzzy_rules = FuzzyRules(self.variables)
        self.simulation = ctrl.ControlSystemSimulation(
            self.fuzzy_rules.control_system
        )
        
        # Son hesaplama sonuçları (cache)
        self._last_inputs = None
        self._last_result = None
    
    def evaluate(self, volatility: float, rsi: float, 
                 sentiment: float, panic_level: float) -> dict:
        """
        Giriş değerlerini değerlendirir ve karar üretir.
        
        Args:
            volatility: Volatilite değeri (0-100)
            rsi: RSI değeri (0-100)
            sentiment: Duygu skoru (-1 ile +1)
            panic_level: Panik seviyesi (0-100)
        
        Returns:
            dict: Karar ve risk bilgilerini içeren sözlük
                - decision: Karar etiketi (AL, SAT, vb.)
                - decision_score: Ham karar skoru (0-100)
                - decision_category: Kategori kodu
                - decision_emoji: Emoji göstergesi
                - risk: Risk etiketi
                - risk_score: Ham risk skoru (0-100)
                - risk_category: Kategori kodu
                - risk_emoji: Emoji göstergesi
                - inputs: Giriş değerleri
                - membership_degrees: Üyelik dereceleri
        
        Raises:
            ValueError: Geçersiz giriş değerleri için
        """
        # Giriş doğrulama
        self._validate_inputs(volatility, rsi, sentiment, panic_level)
        
        # Giriş değerlerini ayarla
        self.simulation.input['volatility'] = volatility
        self.simulation.input['rsi'] = rsi
        self.simulation.input['sentiment'] = sentiment
        self.simulation.input['panic'] = panic_level
        
        # Hesaplama yap
        try:
            self.simulation.compute()
        except Exception as e:
            # Hesaplama başarısız olursa varsayılan değerler döndür
            return self._get_default_result(volatility, rsi, sentiment, panic_level, str(e))
        
        # Sonuçları al
        decision_score = self.simulation.output['decision']
        risk_score = self.simulation.output['risk']
        
        # Kategorileri belirle
        decision_category = self._get_decision_category(decision_score)
        risk_category = self._get_risk_category(risk_score)
        
        # Üyelik derecelerini hesapla
        membership_degrees = self._calculate_membership_degrees(
            volatility, rsi, sentiment, panic_level
        )
        
        # Sonuç sözlüğü oluştur
        result = {
            # Karar bilgileri
            'decision': self.DECISION_LABELS[decision_category],
            'decision_score': round(decision_score, 2),
            'decision_category': decision_category,
            'decision_emoji': self.DECISION_EMOJIS[decision_category],
            
            # Risk bilgileri
            'risk': self.RISK_LABELS[risk_category],
            'risk_score': round(risk_score, 2),
            'risk_category': risk_category,
            'risk_emoji': self.RISK_EMOJIS[risk_category],
            
            # Giriş değerleri
            'inputs': {
                'volatility': volatility,
                'rsi': rsi,
                'sentiment': sentiment,
                'panic_level': panic_level
            },
            
            # Üyelik dereceleri
            'membership_degrees': membership_degrees,
            
            # Ek bilgiler
            'confidence': self._calculate_confidence(decision_score),
            'active_rules': self._get_active_rules_info(
                volatility, rsi, sentiment, panic_level
            )
        }
        
        # Cache'e kaydet
        self._last_inputs = (volatility, rsi, sentiment, panic_level)
        self._last_result = result
        
        return result
    
    def _validate_inputs(self, volatility: float, rsi: float,
                         sentiment: float, panic_level: float):
        """Giriş değerlerini doğrular."""
        errors = []
        
        if not 0 <= volatility <= 100:
            errors.append(f"Volatilite 0-100 arasında olmalı, verilen: {volatility}")
        
        if not 0 <= rsi <= 100:
            errors.append(f"RSI 0-100 arasında olmalı, verilen: {rsi}")
        
        if not -1 <= sentiment <= 1:
            errors.append(f"Duygu skoru -1 ile +1 arasında olmalı, verilen: {sentiment}")
        
        if not 0 <= panic_level <= 100:
            errors.append(f"Panik seviyesi 0-100 arasında olmalı, verilen: {panic_level}")
        
        if errors:
            raise ValueError("\n".join(errors))
    
    def _get_decision_category(self, score: float) -> str:
        """Karar skorundan kategori belirler."""
        for category, (low, high) in self.DECISION_THRESHOLDS.items():
            if low <= score < high:
                return category
        return 'guclu_al' if score >= 80 else 'guclu_sat'
    
    def _get_risk_category(self, score: float) -> str:
        """Risk skorundan kategori belirler."""
        for category, (low, high) in self.RISK_THRESHOLDS.items():
            if low <= score < high:
                return category
        return 'cok_yuksek' if score >= 75 else 'dusuk'
    
    def _calculate_confidence(self, decision_score: float) -> float:
        """
        Karar güven skorunu hesaplar.
        Merkeze (50) yakın değerler düşük güven, uçlara yakın değerler yüksek güven.
        """
        # 0 veya 100'e yakınlık = yüksek güven
        distance_from_center = abs(decision_score - 50)
        confidence = distance_from_center / 50  # 0-1 arasında
        return round(confidence, 2)
    
    def _calculate_membership_degrees(self, volatility: float, rsi: float,
                                       sentiment: float, panic_level: float) -> dict:
        """Her değişken için üyelik derecelerini hesaplar."""
        import skfuzzy as fuzz
        
        v = self.variables
        
        return {
            'volatility': {
                'dusuk': round(fuzz.interp_membership(v.volatility.universe, 
                              v.volatility['dusuk'].mf, volatility), 3),
                'orta': round(fuzz.interp_membership(v.volatility.universe,
                             v.volatility['orta'].mf, volatility), 3),
                'yuksek': round(fuzz.interp_membership(v.volatility.universe,
                               v.volatility['yuksek'].mf, volatility), 3)
            },
            'rsi': {
                'asiri_satim': round(fuzz.interp_membership(v.rsi.universe,
                                    v.rsi['asiri_satim'].mf, rsi), 3),
                'normal': round(fuzz.interp_membership(v.rsi.universe,
                               v.rsi['normal'].mf, rsi), 3),
                'asiri_alim': round(fuzz.interp_membership(v.rsi.universe,
                                   v.rsi['asiri_alim'].mf, rsi), 3)
            },
            'sentiment': {
                'negatif': round(fuzz.interp_membership(v.sentiment.universe,
                                v.sentiment['negatif'].mf, sentiment), 3),
                'notr': round(fuzz.interp_membership(v.sentiment.universe,
                             v.sentiment['notr'].mf, sentiment), 3),
                'pozitif': round(fuzz.interp_membership(v.sentiment.universe,
                                v.sentiment['pozitif'].mf, sentiment), 3)
            },
            'panic': {
                'dusuk': round(fuzz.interp_membership(v.panic.universe,
                              v.panic['dusuk'].mf, panic_level), 3),
                'orta': round(fuzz.interp_membership(v.panic.universe,
                             v.panic['orta'].mf, panic_level), 3),
                'yuksek': round(fuzz.interp_membership(v.panic.universe,
                               v.panic['yuksek'].mf, panic_level), 3),
                'cok_yuksek': round(fuzz.interp_membership(v.panic.universe,
                                   v.panic['cok_yuksek'].mf, panic_level), 3)
            }
        }
    
    def _get_active_rules_info(self, volatility: float, rsi: float,
                                sentiment: float, panic_level: float) -> list:
        """
        Aktif kurallar hakkında bilgi döndürür.
        Hangi kuralların tetiklendiğini gösterir.
        """
        # Basitleştirilmiş aktif kural tespiti
        active_rules = []
        
        # RSI bazlı temel kurallar
        if rsi < 35:
            if sentiment > 0.2:
                active_rules.append("RSI aşırı satım + Pozitif duygu → AL eğilimi")
            elif sentiment < -0.2:
                active_rules.append("RSI aşırı satım + Negatif duygu → GÖZLEMLE")
            else:
                active_rules.append("RSI aşırı satım → Potansiyel AL")
        elif rsi > 65:
            if sentiment < -0.2:
                active_rules.append("RSI aşırı alım + Negatif duygu → SAT eğilimi")
            elif panic_level > 60:
                active_rules.append("RSI aşırı alım + Yüksek panik → GÜÇLÜ SAT")
            else:
                active_rules.append("RSI aşırı alım → Potansiyel SAT")
        else:
            active_rules.append("RSI normal bölgede")
        
        # Panik bazlı kurallar
        if panic_level > 80:
            active_rules.append("Çok yüksek panik seviyesi tespit edildi")
        elif panic_level > 60:
            active_rules.append("Yüksek panik seviyesi")
        
        # Volatilite bazlı kurallar
        if volatility > 70:
            active_rules.append("Yüksek volatilite → Artan risk")
        elif volatility < 30:
            active_rules.append("Düşük volatilite → Kararlı piyasa")
        
        return active_rules
    
    def _get_default_result(self, volatility: float, rsi: float,
                            sentiment: float, panic_level: float,
                            error_msg: str) -> dict:
        """Hesaplama başarısız olduğunda varsayılan sonuç."""
        return {
            'decision': 'GÖZLEMLE',
            'decision_score': 50.0,
            'decision_category': 'gozlemle',
            'decision_emoji': '🟡',
            'risk': 'ORTA',
            'risk_score': 50.0,
            'risk_category': 'orta',
            'risk_emoji': '😐',
            'inputs': {
                'volatility': volatility,
                'rsi': rsi,
                'sentiment': sentiment,
                'panic_level': panic_level
            },
            'membership_degrees': {},
            'confidence': 0.0,
            'active_rules': [f"Hesaplama hatası: {error_msg}"],
            'error': error_msg
        }
    
    def get_recommendation_text(self, result: dict) -> str:
        """
        Sonuç için insanlar tarafından okunabilir öneri metni oluşturur.
        
        Args:
            result: evaluate() metodunun döndürdüğü sonuç sözlüğü
        
        Returns:
            str: Öneri metni
        """
        decision = result['decision']
        risk = result['risk']
        confidence = result['confidence']
        
        # Temel öneri
        recommendations = {
            'GÜÇLÜ AL': "Piyasa koşulları alım için çok uygun görünüyor. "
                       "Yatırımcı psikolojisi ve teknik göstergeler güçlü alım sinyali veriyor.",
            'AL': "Piyasa koşulları alım için olumlu. "
                  "Dikkatli bir şekilde pozisyon açmayı düşünebilirsiniz.",
            'GÖZLEMLE': "Piyasa kararsız görünüyor. "
                       "Daha net sinyaller için beklemeniz önerilir.",
            'SAT': "Piyasa koşulları satış için işaret veriyor. "
                   "Pozisyonunuzu azaltmayı düşünebilirsiniz.",
            'GÜÇLÜ SAT': "Dikkat! Piyasa koşulları olumsuz. "
                        "Pozisyondan çıkmayı veya koruma almayı düşünün."
        }
        
        # Risk uyarısı
        risk_warnings = {
            'DÜŞÜK': "Risk seviyesi düşük, işlemler görece güvenli.",
            'ORTA': "Orta düzeyde risk mevcut, temkinli olun.",
            'YÜKSEK': "Risk seviyesi yüksek! Sadece kaybedebileceğiniz miktarla işlem yapın.",
            'ÇOK YÜKSEK': "⚠️ Çok yüksek risk! Piyasa koşulları oldukça tehlikeli."
        }
        
        # Güven notu
        if confidence > 0.7:
            confidence_note = "Bu sinyal güçlü ve güvenilir görünüyor."
        elif confidence > 0.4:
            confidence_note = "Sinyal orta güçte, ek doğrulama önerilir."
        else:
            confidence_note = "Sinyal zayıf, dikkatli olun."
        
        text = f"""
📊 KARAR: {result['decision_emoji']} {decision}
⚠️ RİSK: {result['risk_emoji']} {risk}

{recommendations.get(decision, '')}

{risk_warnings.get(risk, '')}

💡 {confidence_note}
        """.strip()
        
        return text
    
    def get_variables(self) -> FuzzyVariables:
        """Bulanık değişkenleri döndürür."""
        return self.variables
    
    def get_rule_count(self) -> int:
        """Kural sayısını döndürür."""
        return self.fuzzy_rules.get_rule_count()


# Test senaryoları
def run_test_scenarios():
    """Örnek senaryolarla sistemi test eder."""
    engine = FuzzyTradingEngine()
    
    scenarios = [
        # (isim, volatilite, rsi, duygu, panik)
        ("Mükemmel Dip Alım", 15, 22, 0.6, 10),
        ("Normal Piyasa", 40, 50, 0.0, 25),
        ("Panikli Satış", 75, 78, -0.7, 85),
        ("Aşırı Alımda Tepe", 60, 82, 0.2, 45),
        ("Kontrarian Fırsat", 50, 18, -0.3, 90),
        ("Sakin Boğa Piyasası", 20, 55, 0.5, 15),
        ("Volatil Korku", 85, 35, -0.5, 70),
    ]
    
    print("=" * 80)
    print("BULANIK MANTIK KRİPTO AL/SAT SİSTEMİ - TEST SENARYOLARI")
    print("=" * 80)
    
    for name, vol, rsi, sent, panic in scenarios:
        print(f"\n📌 Senaryo: {name}")
        print(f"   Girdiler: Volatilite={vol}%, RSI={rsi}, Duygu={sent:+.1f}, Panik={panic}%")
        
        result = engine.evaluate(vol, rsi, sent, panic)
        
        print(f"   ➡️ Karar: {result['decision_emoji']} {result['decision']} "
              f"(Skor: {result['decision_score']:.1f})")
        print(f"   ➡️ Risk: {result['risk_emoji']} {result['risk']} "
              f"(Skor: {result['risk_score']:.1f})")
        print(f"   ➡️ Güven: {result['confidence']:.0%}")
        
        print("-" * 40)


if __name__ == "__main__":
    run_test_scenarios()
