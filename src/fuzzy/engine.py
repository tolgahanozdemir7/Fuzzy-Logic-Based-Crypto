"""
Gelişmiş Bulanık Mantık Çıkarım Motoru

Bu modül, profesyonel bulanık mantık sisteminin ana motorunu içerir.
7 giriş değişkenini işler ve 4 çıkış değişkeni üretir.

Özellikler:
    - Çoklu çıkış desteği (karar, risk, pozisyon boyutu, güven)
    - Kullanıcı portföy entegrasyonu
    - Kişisel risk profili entegrasyonu
    - Açıklanabilir AI (XAI) raporlama

Kullanım:
    engine = AdvancedFuzzyTradingEngine()
    result = engine.evaluate(
        volatility=35, rsi=28, sentiment=0.4, panic_level=20,
        trend=45, user_risk_tolerance=50, portfolio_exposure=30
    )
"""

import numpy as np
from skfuzzy import control as ctrl
import skfuzzy as fuzz
from typing import Dict, Optional, Tuple
from .variables import AdvancedFuzzyVariables
from .rules import AdvancedFuzzyRules


class AdvancedFuzzyTradingEngine:
    """
    Gelişmiş bulanık mantık tabanlı kripto al/sat karar motoru.
    
    7 giriş değişkeni ve 4 çıkış değişkeni ile çalışır.
    Kullanıcı portföy ve risk profili entegrasyonu destekler.
    
    Attributes:
        variables: Gelişmiş bulanık değişkenler
        rules: Gelişmiş kural tabanı (59 kural)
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
        'cok_dusuk': (0, 20),
        'dusuk': (20, 40),
        'orta': (40, 60),
        'yuksek': (60, 80),
        'cok_yuksek': (80, 100)
    }
    
    # Pozisyon boyutu eşik değerleri
    POSITION_THRESHOLDS = {
        'sifir': (0, 10),
        'cok_kucuk': (10, 25),
        'kucuk': (25, 40),
        'orta': (40, 60),
        'buyuk': (60, 80),
        'maksimum': (80, 100)
    }
    
    # Güven eşik değerleri
    CONFIDENCE_THRESHOLDS = {
        'cok_dusuk': (0, 25),
        'dusuk': (25, 45),
        'orta': (45, 65),
        'yuksek': (65, 85),
        'cok_yuksek': (85, 100)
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
        'cok_dusuk': 'ÇOK DÜŞÜK',
        'dusuk': 'DÜŞÜK',
        'orta': 'ORTA',
        'yuksek': 'YÜKSEK',
        'cok_yuksek': 'ÇOK YÜKSEK'
    }
    
    POSITION_LABELS = {
        'sifir': 'POZİSYON YOK',
        'cok_kucuk': 'ÇOK KÜÇÜK',
        'kucuk': 'KÜÇÜK',
        'orta': 'ORTA',
        'buyuk': 'BÜYÜK',
        'maksimum': 'MAKSİMUM'
    }
    
    CONFIDENCE_LABELS = {
        'cok_dusuk': 'ÇOK DÜŞÜK',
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
        'cok_dusuk': '🛡️',
        'dusuk': '😌',
        'orta': '😐',
        'yuksek': '😰',
        'cok_yuksek': '🚨'
    }
    
    POSITION_EMOJIS = {
        'sifir': '⭕',
        'cok_kucuk': '🔹',
        'kucuk': '🔷',
        'orta': '🔵',
        'buyuk': '🔶',
        'maksimum': '🔴'
    }
    
    CONFIDENCE_EMOJIS = {
        'cok_dusuk': '❓',
        'dusuk': '🤔',
        'orta': '😐',
        'yuksek': '👍',
        'cok_yuksek': '💪'
    }
    
    def __init__(self):
        """Gelişmiş bulanık mantık motorunu başlatır."""
        self.variables = AdvancedFuzzyVariables()
        self.fuzzy_rules = AdvancedFuzzyRules(self.variables)
        self.simulation = ctrl.ControlSystemSimulation(
            self.fuzzy_rules.control_system
        )
        
        # Cache
        self._last_inputs = None
        self._last_result = None
    
    def evaluate(self, volatility: float, rsi: float, 
                 sentiment: float, panic_level: float,
                 trend: float = 0, 
                 user_risk_tolerance: float = 50,
                 portfolio_exposure: float = 25,
                 technical_weight: float = 50) -> dict:
        """
        Giriş değerlerini değerlendirir ve çoklu çıkış üretir.
        
        Args:
            volatility: Volatilite değeri (0-100)
            rsi: RSI değeri (0-100)
            sentiment: Duygu skoru (-1 ile +1)
            panic_level: Panik seviyesi (0-100)
            trend: Trend değeri (-100 ile +100)
            user_risk_tolerance: Kullanıcı risk toleransı (0-100)
            portfolio_exposure: Portföy exposure (0-100)
            technical_weight: Teknik analiz ağırlığı (0-100)
                0 = Sadece kullanıcı tercihi
                100 = Sadece teknik analiz
                50 = Dengeli
        
        Returns:
            dict: Kapsamlı sonuç sözlüğü
                - decision: Karar bilgileri
                - risk: Risk bilgileri
                - position_size: Pozisyon boyutu bilgileri
                - confidence: Güven bilgileri
                - inputs: Giriş değerleri
                - membership_degrees: Üyelik dereceleri
                - active_rules: Aktif kurallar
                - recommendation: Öneri metni
                - technical_signal: Teknik analiz sinyali
                - user_signal: Kullanıcı tercihi sinyali
        """
        # Ağırlık oranlarını hesapla (0-1 arası)
        tech_ratio = technical_weight / 100.0
        user_ratio = 1.0 - tech_ratio
        
        # --- TEKNİK ANALİZ SİNYALİ HESAPLA ---
        # RSI bazlı sinyal: < 30 = AL, > 70 = SAT
        if rsi < 30:
            rsi_signal = 80  # AL sinyali
        elif rsi > 70:
            rsi_signal = 20  # SAT sinyali
        else:
            rsi_signal = 50  # Nötr
        
        # Trend bazlı sinyal: pozitif = AL, negatif = SAT
        trend_signal = 50 + (trend / 2)  # -100/+100 -> 0/100 arası
        
        # Panik bazlı (kontrarian): Yüksek panik = AL fırsatı
        if panic_level > 60:
            panic_signal = 70  # Yüksek panik = AL
        elif panic_level < 20:
            panic_signal = 30  # Düşük panik = dikkatli ol
        else:
            panic_signal = 50  # Nötr
        
        # Volatilite bazlı
        if volatility > 50:
            vol_signal = 40  # Yüksek volatilite = dikkatli
        elif volatility < 20:
            vol_signal = 60  # Düşük volatilite = güvenli
        else:
            vol_signal = 50  # Nötr
        
        # Teknik sinyal ortalaması
        technical_signal = (rsi_signal + trend_signal + panic_signal + vol_signal) / 4
        
        # --- KULLANICI TERCİHİ SİNYALİ HESAPLA ---
        # Sentiment: -1/+1 -> 0/100
        sentiment_signal = (sentiment + 1) * 50
        
        # Risk toleransı: Yüksek tolerans = daha riskli karar kabul
        risk_signal = user_risk_tolerance
        
        # Exposure: Yüksek exposure = SAT yönelimi
        if portfolio_exposure > 70:
            exposure_signal = 30  # Yüksek exposure = SAT
        elif portfolio_exposure < 20:
            exposure_signal = 70  # Düşük exposure = AL
        else:
            exposure_signal = 50  # Nötr
        
        # Kullanıcı sinyali ortalaması
        user_signal = (sentiment_signal + risk_signal * 0.5 + exposure_signal * 0.5) / 2
        # Giriş doğrulama
        self._validate_inputs(volatility, rsi, sentiment, panic_level,
                             trend, user_risk_tolerance, portfolio_exposure)
        
        # Giriş değerlerini ayarla
        self.simulation.input['volatility'] = volatility
        self.simulation.input['rsi'] = rsi
        self.simulation.input['sentiment'] = sentiment
        self.simulation.input['panic'] = panic_level
        self.simulation.input['trend'] = trend
        self.simulation.input['user_risk_tolerance'] = user_risk_tolerance
        self.simulation.input['portfolio_exposure'] = portfolio_exposure
        
        # Hesaplama yap
        try:
            self.simulation.compute()
        except Exception as e:
            return self._get_default_result(
                volatility, rsi, sentiment, panic_level,
                trend, user_risk_tolerance, portfolio_exposure, str(e)
            )
        
        # Fuzzy çıkış değerlerini al
        fuzzy_decision = self.simulation.output['decision']
        risk_score = self.simulation.output['risk']
        position_size_score = self.simulation.output['position_size']
        confidence_score = self.simulation.output['confidence']
        
        # === AĞIRLIKLI SKOR HESAPLAMA ===
        # Fuzzy sonuç ile teknik/kullanıcı sinyallerini harmanlayarak final skor üret
        
        # Teknik ve kullanıcı sinyallerinin weighted birleşimi
        blended_signal = (technical_signal * tech_ratio) + (user_signal * user_ratio)
        
        # Fuzzy karar skorunu blended signal ile harmanlama (50-50)
        # Bu, fuzzy kuralların verdiği kararı teknik/user dengesine göre ayarlar
        decision_score = (fuzzy_decision * 0.6) + (blended_signal * 0.4)
        
        # Sınırları kontrol et
        decision_score = max(0, min(100, decision_score))
        
        # Kategorileri belirle
        decision_category = self._get_category(decision_score, self.DECISION_THRESHOLDS, 'gozlemle')
        risk_category = self._get_category(risk_score, self.RISK_THRESHOLDS, 'orta')
        position_category = self._get_category(position_size_score, self.POSITION_THRESHOLDS, 'kucuk')
        confidence_category = self._get_category(confidence_score, self.CONFIDENCE_THRESHOLDS, 'orta')
        
        # Üyelik derecelerini hesapla
        membership_degrees = self._calculate_membership_degrees(
            volatility, rsi, sentiment, panic_level,
            trend, user_risk_tolerance, portfolio_exposure
        )
        
        # Inputs dict
        inputs = {
            'volatility': volatility,
            'rsi': rsi,
            'sentiment': sentiment,
            'panic_level': panic_level,
            'trend': trend,
            'user_risk_tolerance': user_risk_tolerance,
            'portfolio_exposure': portfolio_exposure
        }
        
        # Sonuç sözlüğü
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
            
            # Pozisyon boyutu bilgileri
            'position_size': self.POSITION_LABELS[position_category],
            'position_size_score': round(position_size_score, 2),
            'position_size_category': position_category,
            'position_size_emoji': self.POSITION_EMOJIS[position_category],
            'position_percentage': self._calculate_position_percentage(position_size_score),
            
            # Güven bilgileri
            'confidence': self.CONFIDENCE_LABELS[confidence_category],
            'confidence_score': round(confidence_score, 2),
            'confidence_category': confidence_category,
            'confidence_emoji': self.CONFIDENCE_EMOJIS[confidence_category],
            
            # Giriş değerleri
            'inputs': inputs,
            
            # Üyelik dereceleri
            'membership_degrees': membership_degrees,
            
            # Aktif kurallar
            'active_rules': self._get_active_rules_info(inputs),
            
            # === AĞIRLIK BİLGİLERİ ===
            'technical_signal': round(technical_signal, 1),
            'user_signal': round(user_signal, 1),
            'blended_signal': round(blended_signal, 1),
            'fuzzy_decision': round(fuzzy_decision, 1),
            'technical_weight': technical_weight,
            
            # Ek metrikler
            'overall_signal_strength': self._calculate_signal_strength(
                decision_score, confidence_score
            ),
            'risk_reward_ratio': self._calculate_risk_reward(
                decision_score, risk_score, position_size_score
            )
        }
        
        # Cache'e kaydet
        self._last_inputs = inputs
        self._last_result = result
        
        return result
    
    def evaluate_simple(self, volatility: float, rsi: float,
                        sentiment: float, panic_level: float) -> dict:
        """
        Basit değerlendirme (4 girişle).
        
        Geriye uyumluluk için. Varsayılan değerlerle tam evaluate çağırır.
        """
        return self.evaluate(
            volatility=volatility,
            rsi=rsi,
            sentiment=sentiment,
            panic_level=panic_level,
            trend=0,
            user_risk_tolerance=50,
            portfolio_exposure=25
        )
    
    def _validate_inputs(self, volatility: float, rsi: float,
                         sentiment: float, panic_level: float,
                         trend: float, user_risk_tolerance: float,
                         portfolio_exposure: float):
        """Giriş değerlerini doğrular."""
        errors = []
        
        if not 0 <= volatility <= 100:
            errors.append(f"Volatilite 0-100 arasında olmalı: {volatility}")
        if not 0 <= rsi <= 100:
            errors.append(f"RSI 0-100 arasında olmalı: {rsi}")
        if not -1 <= sentiment <= 1:
            errors.append(f"Duygu -1 ile +1 arasında olmalı: {sentiment}")
        if not 0 <= panic_level <= 100:
            errors.append(f"Panik 0-100 arasında olmalı: {panic_level}")
        if not -100 <= trend <= 100:
            errors.append(f"Trend -100 ile +100 arasında olmalı: {trend}")
        if not 0 <= user_risk_tolerance <= 100:
            errors.append(f"Risk toleransı 0-100 arasında olmalı: {user_risk_tolerance}")
        if not 0 <= portfolio_exposure <= 100:
            errors.append(f"Exposure 0-100 arasında olmalı: {portfolio_exposure}")
        
        if errors:
            raise ValueError("\n".join(errors))
    
    def _get_category(self, score: float, thresholds: dict, default: str) -> str:
        """Skordan kategori belirler."""
        for category, (low, high) in thresholds.items():
            if low <= score < high:
                return category
        return default
    
    def _calculate_position_percentage(self, score: float) -> float:
        """Pozisyon boyutu skorundan yüzde hesaplar."""
        # 0-100 skorunu 0-10% aralığına map et (güvenli pozisyon boyutları için)
        return round(score * 0.1, 2)
    
    def _calculate_signal_strength(self, decision: float, confidence: float) -> float:
        """Sinyal gücü hesaplar."""
        # Kararın merkeze uzaklığı * güven
        distance_from_center = abs(decision - 50)
        return round((distance_from_center / 50) * (confidence / 100) * 100, 2)
    
    def _calculate_risk_reward(self, decision: float, risk: float,
                                position: float) -> float:
        """Risk/ödül oranı hesaplar."""
        if risk == 0:
            risk = 1
        reward = abs(decision - 50)
        return round(reward / risk * position / 50, 2)
    
    def _calculate_membership_degrees(self, volatility: float, rsi: float,
                                       sentiment: float, panic_level: float,
                                       trend: float, user_risk_tolerance: float,
                                       portfolio_exposure: float) -> dict:
        """Her değişken için üyelik derecelerini hesaplar."""
        v = self.variables
        
        result = {}
        
        # Volatilite
        result['volatility'] = {
            term: round(fuzz.interp_membership(v.volatility.universe,
                       v.volatility[term].mf, volatility), 3)
            for term in ['cok_dusuk', 'dusuk', 'orta', 'yuksek', 'cok_yuksek']
        }
        
        # RSI
        result['rsi'] = {
            term: round(fuzz.interp_membership(v.rsi.universe,
                       v.rsi[term].mf, rsi), 3)
            for term in ['asiri_satim', 'dusuk', 'normal', 'yuksek', 'asiri_alim']
        }
        
        # Sentiment
        result['sentiment'] = {
            term: round(fuzz.interp_membership(v.sentiment.universe,
                       v.sentiment[term].mf, sentiment), 3)
            for term in ['cok_negatif', 'negatif', 'notr', 'pozitif', 'cok_pozitif']
        }
        
        # Panic
        result['panic'] = {
            term: round(fuzz.interp_membership(v.panic.universe,
                       v.panic[term].mf, panic_level), 3)
            for term in ['yok', 'dusuk', 'orta', 'yuksek', 'ekstrem']
        }
        
        # Trend
        result['trend'] = {
            term: round(fuzz.interp_membership(v.trend.universe,
                       v.trend[term].mf, trend), 3)
            for term in ['guclu_dusus', 'dusus', 'yatay', 'yukselis', 'guclu_yukselis']
        }
        
        # User Risk Tolerance
        result['user_risk_tolerance'] = {
            term: round(fuzz.interp_membership(v.user_risk_tolerance.universe,
                       v.user_risk_tolerance[term].mf, user_risk_tolerance), 3)
            for term in ['konservatif', 'dengeli', 'agresif']
        }
        
        # Portfolio Exposure
        result['portfolio_exposure'] = {
            term: round(fuzz.interp_membership(v.portfolio_exposure.universe,
                       v.portfolio_exposure[term].mf, portfolio_exposure), 3)
            for term in ['bos', 'dusuk', 'orta', 'yuksek', 'asiri']
        }
        
        return result
    
    def _get_active_rules_info(self, inputs: dict) -> list:
        """Aktif kurallar hakkında bilgi döndürür."""
        active_rules = []
        
        rsi = inputs['rsi']
        trend = inputs['trend']
        sentiment = inputs['sentiment']
        panic = inputs['panic_level']
        exposure = inputs['portfolio_exposure']
        risk_tolerance = inputs['user_risk_tolerance']
        
        # RSI bazlı kurallar
        if rsi < 30:
            if sentiment > 0.3:
                active_rules.append("📈 RSI aşırı satım + Pozitif duygu → GÜÇLÜ AL sinyali")
            else:
                active_rules.append("📊 RSI aşırı satımda → Potansiyel AL fırsatı")
        elif rsi > 70:
            if sentiment < -0.3:
                active_rules.append("📉 RSI aşırı alım + Negatif duygu → GÜÇLÜ SAT sinyali")
            else:
                active_rules.append("⚠️ RSI aşırı alımda → Potansiyel SAT")
        
        # Trend bazlı kurallar
        if trend > 50:
            active_rules.append("🚀 Güçlü yükseliş trendi tespit edildi")
        elif trend < -50:
            active_rules.append("📉 Güçlü düşüş trendi tespit edildi")
        
        # Panik bazlı kurallar
        if panic > 80:
            active_rules.append("🚨 Ekstrem panik seviyesi!")
        elif panic > 60:
            active_rules.append("😰 Yüksek panik seviyesi")
        
        # Portföy bazlı kurallar
        if exposure > 80:
            active_rules.append("⚠️ Aşırı yüksek pozisyon - Risk azaltma önerilir")
        elif exposure < 10:
            active_rules.append("💰 Düşük pozisyon - Fırsat değerlendirilebilir")
        
        # Kişiselleştirilmiş kurallar
        if risk_tolerance < 35:
            active_rules.append("🛡️ Konservatif profil - Düşük riskli işlemler önerilir")
        elif risk_tolerance > 65:
            active_rules.append("🎯 Agresif profil - Yüksek risk/ödül fırsatları")
        
        return active_rules
    
    def _get_default_result(self, volatility: float, rsi: float,
                            sentiment: float, panic_level: float,
                            trend: float, user_risk_tolerance: float,
                            portfolio_exposure: float,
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
            'position_size': 'KÜÇÜK',
            'position_size_score': 25.0,
            'position_size_category': 'kucuk',
            'position_size_emoji': '🔷',
            'position_percentage': 2.5,
            'confidence': 'DÜŞÜK',
            'confidence_score': 30.0,
            'confidence_category': 'dusuk',
            'confidence_emoji': '🤔',
            'inputs': {
                'volatility': volatility,
                'rsi': rsi,
                'sentiment': sentiment,
                'panic_level': panic_level,
                'trend': trend,
                'user_risk_tolerance': user_risk_tolerance,
                'portfolio_exposure': portfolio_exposure
            },
            'membership_degrees': {},
            'active_rules': [f"⚠️ Hesaplama hatası: {error_msg}"],
            'overall_signal_strength': 0.0,
            'risk_reward_ratio': 0.0,
            'error': error_msg
        }
    
    def get_recommendation_text(self, result: dict) -> str:
        """Sonuç için insanlar tarafından okunabilir öneri metni oluşturur."""
        decision = result['decision']
        risk = result['risk']
        position = result['position_size']
        confidence = result['confidence']
        
        recommendations = {
            'GÜÇLÜ AL': "🚀 Piyasa koşulları çok uygun! Agresif alım düşünülebilir.",
            'AL': "📈 Olumlu koşullar. Pozisyon açmayı düşünebilirsiniz.",
            'GÖZLEMLE': "👀 Belirsizlik var. Pozisyon almadan önce bekleyin.",
            'SAT': "📉 Olumsuz sinyaller. Pozisyon kapatmayı düşünün.",
            'GÜÇLÜ SAT': "🚨 Acil çıkış önerilir! Risk yönetimi öncelikli."
        }
        
        risk_notes = {
            'ÇOK DÜŞÜK': "✅ Risk minimal.",
            'DÜŞÜK': "✅ Risk kabul edilebilir.",
            'ORTA': "⚠️ Orta düzey risk var.",
            'YÜKSEK': "⚠️ Yüksek risk! Dikkatli olun.",
            'ÇOK YÜKSEK': "🚨 Çok yüksek risk! Sadece kaybedebileceğiniz kadar."
        }
        
        confidence_notes = {
            'ÇOK YÜKSEK': "💪 Bu sinyal çok güvenilir.",
            'YÜKSEK': "👍 Sinyal güvenilir.",
            'ORTA': "😐 Sinyal orta güçte.",
            'DÜŞÜK': "🤔 Sinyal zayıf, ek doğrulama önerilir.",
            'ÇOK DÜŞÜK': "❓ Sinyal çok zayıf, dikkatli olun."
        }
        
        text = f"""
📊 KARAR: {result['decision_emoji']} {decision}
⚠️ RİSK: {result['risk_emoji']} {risk}
📐 POZİSYON: {result['position_size_emoji']} {position} (Max %{result['position_percentage']})
💡 GÜVEN: {result['confidence_emoji']} {confidence}

{recommendations.get(decision, '')}

{risk_notes.get(risk, '')}

{confidence_notes.get(confidence, '')}

📈 Sinyal Gücü: %{result.get('overall_signal_strength', 0):.0f}
📊 Risk/Ödül: {result.get('risk_reward_ratio', 0):.2f}
        """.strip()
        
        return text
    
    def get_variables(self) -> AdvancedFuzzyVariables:
        """Bulanık değişkenleri döndürür."""
        return self.variables
    
    def get_rule_count(self) -> int:
        """Kural sayısını döndürür."""
        return self.fuzzy_rules.get_rule_count()


# Geriye uyumluluk
FuzzyTradingEngine = AdvancedFuzzyTradingEngine


def run_test_scenarios():
    """Örnek senaryolarla sistemi test eder."""
    engine = AdvancedFuzzyTradingEngine()
    
    scenarios = [
        ("Mükemmel Dip Alım", 15, 22, 0.6, 10, 60, 50, 10),
        ("Normal Piyasa", 40, 50, 0.0, 25, 0, 50, 50),
        ("Panikli Satış", 75, 78, -0.7, 85, -70, 50, 80),
        ("Konservatif Kullanıcı", 40, 35, 0.3, 20, 30, 25, 30),
        ("Agresif Kullanıcı", 50, 25, 0.4, 40, 50, 85, 20),
        ("Aşırı Exposure", 30, 55, 0.2, 15, 40, 50, 95),
        ("Boş Portföy Fırsatı", 25, 20, 0.5, 10, 50, 50, 5),
    ]
    
    print("=" * 80)
    print("GELİŞMİŞ BULANIK MANTIK KRİPTO AL/SAT SİSTEMİ - TEST")
    print(f"Toplam Kural Sayısı: {engine.get_rule_count()}")
    print("=" * 80)
    
    for name, vol, rsi, sent, panic, trend, risk_tol, exposure in scenarios:
        print(f"\n📌 Senaryo: {name}")
        print(f"   Girdiler: Vol={vol}%, RSI={rsi}, Duygu={sent:+.1f}, "
              f"Panik={panic}%, Trend={trend}, RiskTol={risk_tol}, Exp={exposure}%")
        
        result = engine.evaluate(vol, rsi, sent, panic, trend, risk_tol, exposure)
        
        print(f"   ➡️ {result['decision_emoji']} {result['decision']} "
              f"(Skor: {result['decision_score']:.1f})")
        print(f"   ➡️ {result['risk_emoji']} Risk: {result['risk']} "
              f"(Skor: {result['risk_score']:.1f})")
        print(f"   ➡️ {result['position_size_emoji']} Pozisyon: {result['position_size']} "
              f"(%{result['position_percentage']})")
        print(f"   ➡️ {result['confidence_emoji']} Güven: {result['confidence']} "
              f"(Skor: {result['confidence_score']:.1f})")
        
        print("-" * 40)


if __name__ == "__main__":
    run_test_scenarios()
