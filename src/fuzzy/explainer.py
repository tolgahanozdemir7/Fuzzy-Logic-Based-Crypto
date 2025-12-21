"""
Açıklanabilir AI (XAI) Modülü

Bu modül, bulanık mantık sisteminin kararlarını açıklar.
Kullanıcılara neden belirli bir karar verildiğini anlaşılır
bir şekilde sunar.

Özellikler:
    - Kural aktivasyonu analizi
    - Karar ağacı görselleştirmesi
    - Doğal dil açıklamaları
    - Faktör önem derecelendirmesi
"""

from typing import Dict, List, Tuple
from dataclasses import dataclass
from datetime import datetime


@dataclass
class RuleActivation:
    """Tek bir kural aktivasyonu bilgisi."""
    rule_id: int
    description: str
    activation_level: float
    contribution: str  # 'strong', 'moderate', 'weak'
    factors: List[str]


@dataclass
class ExplanationReport:
    """Karar açıklama raporu."""
    decision: str
    decision_score: float
    summary: str
    key_factors: List[Tuple[str, float, str]]  # (faktör, değer, etki)
    active_rules: List[RuleActivation]
    confidence_reason: str
    risk_reason: str
    recommendation: str
    timestamp: datetime = None
    
    def __post_init__(self):
        if self.timestamp is None:
            self.timestamp = datetime.now()


class FuzzyExplainer:
    """
    Bulanık mantık kararlarını açıklar.
    
    Kullanıcılara:
    - Neden bu karar verildi
    - Hangi faktörler etkili oldu
    - Ne kadar güvenilir
    - Alternatif senaryolar
    
    gibi bilgileri sunar.
    """
    
    # Faktör açıklamaları
    FACTOR_EXPLANATIONS = {
        'volatility': {
            'cok_dusuk': 'Piyasa çok sakin, güvenli işlem ortamı',
            'dusuk': 'Volatilite düşük, risk minimal',
            'orta': 'Normal piyasa koşulları',
            'yuksek': 'Yüksek volatilite, dikkatli olun',
            'cok_yuksek': 'Çok yüksek volatilite, riskli dönem'
        },
        'rsi': {
            'asiri_satim': 'RSI aşırı satımda - potansiyel dip',
            'dusuk': 'RSI düşük - satış baskısı var',
            'normal': 'RSI dengede',
            'yuksek': 'RSI yüksek - alım baskısı var',
            'asiri_alim': 'RSI aşırı alımda - potansiyel tepe'
        },
        'sentiment': {
            'cok_negatif': 'Haberler çok olumsuz',
            'negatif': 'Piyasa duygusu negatif',
            'notr': 'Piyasa duygusu nötr',
            'pozitif': 'Piyasa duygusu pozitif',
            'cok_pozitif': 'Haberler çok olumlu'
        },
        'panic': {
            'yok': 'Panik yok, sakin piyasa',
            'dusuk': 'Hafif endişe',
            'orta': 'Orta düzey panik',
            'yuksek': 'Yüksek panik seviyesi',
            'ekstrem': 'Ekstrem panik - kapitülasyon olabilir'
        },
        'trend': {
            'guclu_dusus': 'Güçlü düşüş trendi',
            'dusus': 'Düşüş trendi',
            'yatay': 'Yatay hareket',
            'yukselis': 'Yükseliş trendi',
            'guclu_yukselis': 'Güçlü yükseliş trendi'
        },
        'user_risk_tolerance': {
            'konservatif': 'Konservatif risk profili',
            'dengeli': 'Dengeli risk profili',
            'agresif': 'Agresif risk profili'
        },
        'portfolio_exposure': {
            'bos': 'Portföy boş, yeni pozisyon fırsatı',
            'dusuk': 'Düşük pozisyon',
            'orta': 'Orta düzey pozisyon',
            'yuksek': 'Yüksek pozisyon',
            'asiri': 'Aşırı pozisyon, risk yüksek'
        }
    }
    
    # Karar açıklamaları
    DECISION_EXPLANATIONS = {
        'guclu_al': "💚 Sistem GÜÇLÜ AL sinyali veriyor. Tüm koşullar olumlu.",
        'al': "🟢 Sistem AL sinyali veriyor. Çoğu koşul olumlu.",
        'gozlemle': "🟡 Sistem BEKLE diyor. Koşullar belirsiz.",
        'sat': "🟠 Sistem SAT sinyali veriyor. Koşullar olumsuzlaşıyor.",
        'guclu_sat': "🔴 Sistem GÜÇLÜ SAT sinyali veriyor. Acil çıkış önerilir."
    }
    
    def __init__(self):
        """Explainer'ı başlatır."""
        pass
    
    def explain(self, result: dict) -> ExplanationReport:
        """
        Bulanık mantık sonucunu açıklar.
        
        Args:
            result: FuzzyTradingEngine.evaluate() çıktısı
        
        Returns:
            ExplanationReport: Detaylı açıklama raporu
        """
        inputs = result.get('inputs', {})
        membership = result.get('membership_degrees', {})
        
        # Anahtar faktörleri belirle
        key_factors = self._identify_key_factors(inputs, membership)
        
        # Aktif kuralları analiz et
        active_rules = self._analyze_active_rules(inputs, result)
        
        # Özet oluştur
        summary = self._generate_summary(result, key_factors)
        
        # Güven nedeni
        confidence_reason = self._explain_confidence(result)
        
        # Risk nedeni
        risk_reason = self._explain_risk(result, inputs)
        
        # Öneri
        recommendation = self._generate_recommendation(result, inputs)
        
        return ExplanationReport(
            decision=result.get('decision', 'GÖZLEMLE'),
            decision_score=result.get('decision_score', 50),
            summary=summary,
            key_factors=key_factors,
            active_rules=active_rules,
            confidence_reason=confidence_reason,
            risk_reason=risk_reason,
            recommendation=recommendation
        )
    
    def _identify_key_factors(self, inputs: dict, 
                               membership: dict) -> List[Tuple[str, float, str]]:
        """Kararı etkileyen ana faktörleri belirler."""
        factors = []
        
        factor_names = {
            'volatility': 'Volatilite',
            'rsi': 'RSI',
            'sentiment': 'Duygu',
            'panic_level': 'Panik',
            'trend': 'Trend',
            'user_risk_tolerance': 'Risk Toleransı',
            'portfolio_exposure': 'Portföy Exposure'
        }
        
        for factor, value in inputs.items():
            if factor in factor_names:
                # Üyelik derecelerine göre baskın kategori bul
                if factor in membership:
                    dominant = max(membership[factor].items(), 
                                  key=lambda x: x[1])
                    category, degree = dominant
                    
                    # Etki belirle
                    effect = self._determine_effect(factor, category, value)
                    
                    factors.append((
                        factor_names[factor],
                        value,
                        effect
                    ))
        
        # Önem derecesine göre sırala
        factors.sort(key=lambda x: abs(x[1] if isinstance(x[1], (int, float)) else 50) - 50, 
                    reverse=True)
        
        return factors[:5]  # En önemli 5 faktör
    
    def _determine_effect(self, factor: str, category: str, value: float) -> str:
        """Faktörün etkisini belirler."""
        # RSI bazlı etki
        if factor == 'rsi':
            if value < 30:
                return "📈 Alım fırsatı (aşırı satım)"
            elif value > 70:
                return "📉 Satış sinyali (aşırı alım)"
            return "➡️ Nötr"
        
        # Trend bazlı etki
        if factor == 'trend':
            if value > 40:
                return "📈 Güçlü yükseliş desteği"
            elif value < -40:
                return "📉 Düşüş baskısı"
            return "➡️ Yatay hareket"
        
        # Panik bazlı etki
        if factor == 'panic_level':
            if value > 70:
                return "⚠️ Yüksek panik - dikkat"
            elif value < 20:
                return "✅ Sakin piyasa"
            return "➡️ Normal"
        
        # Sentiment bazlı etki
        if factor == 'sentiment':
            if value > 0.4:
                return "📈 Olumlu haberler"
            elif value < -0.4:
                return "📉 Olumsuz haberler"
            return "➡️ Nötr haberler"
        
        # Volatilite bazlı etki
        if factor == 'volatility':
            if value > 60:
                return "⚠️ Yüksek risk ortamı"
            elif value < 25:
                return "✅ Düşük risk ortamı"
            return "➡️ Normal volatilite"
        
        # Exposure bazlı etki
        if factor == 'portfolio_exposure':
            if value > 80:
                return "⚠️ Aşırı pozisyon - risk yüksek"
            elif value < 15:
                return "💰 Fırsat var - pozisyon düşük"
            return "➡️ Dengeli pozisyon"
        
        return "➡️ Normal"
    
    def _analyze_active_rules(self, inputs: dict, result: dict) -> List[RuleActivation]:
        """Aktif kuralları analiz eder."""
        activations = []
        
        # Result'tan gelen aktif kuralları kullan
        active_rules_info = result.get('active_rules', [])
        
        for i, rule_info in enumerate(active_rules_info):
            activation = RuleActivation(
                rule_id=i + 1,
                description=rule_info,
                activation_level=0.7,  # Varsayılan
                contribution='moderate',
                factors=self._extract_factors_from_rule(rule_info)
            )
            activations.append(activation)
        
        return activations
    
    def _extract_factors_from_rule(self, rule_description: str) -> List[str]:
        """Kural açıklamasından faktörleri çıkarır."""
        factors = []
        
        keywords = {
            'RSI': 'rsi',
            'volatilite': 'volatility',
            'duygu': 'sentiment',
            'panik': 'panic',
            'trend': 'trend',
            'pozisyon': 'exposure',
            'portföy': 'exposure'
        }
        
        for keyword, factor in keywords.items():
            if keyword.lower() in rule_description.lower():
                factors.append(factor)
        
        return factors
    
    def _generate_summary(self, result: dict, key_factors: list) -> str:
        """Özet açıklama oluşturur."""
        decision = result.get('decision_category', 'gozlemle')
        decision_score = result.get('decision_score', 50)
        
        base_explanation = self.DECISION_EXPLANATIONS.get(
            decision, 
            "Sistem belirsiz bir durum tespit etti."
        )
        
        # En önemli faktörleri ekle
        if key_factors:
            top_factor = key_factors[0]
            base_explanation += f"\n\nEn etkili faktör: {top_factor[0]} ({top_factor[2]})"
        
        return base_explanation
    
    def _explain_confidence(self, result: dict) -> str:
        """Güven seviyesini açıklar."""
        confidence = result.get('confidence_score', 50)
        
        if confidence >= 80:
            return "✅ Çok güvenilir sinyal - tüm göstergeler tutarlı"
        elif confidence >= 60:
            return "👍 Güvenilir sinyal - çoğu gösterge tutarlı"
        elif confidence >= 40:
            return "😐 Orta güven - bazı çelişkili sinyaller var"
        elif confidence >= 20:
            return "🤔 Düşük güven - belirsizlik yüksek"
        else:
            return "❓ Çok düşük güven - ek doğrulama gerekli"
    
    def _explain_risk(self, result: dict, inputs: dict) -> str:
        """Risk seviyesini açıklar."""
        risk = result.get('risk_score', 50)
        volatility = inputs.get('volatility', 50)
        panic = inputs.get('panic_level', 30)
        exposure = inputs.get('portfolio_exposure', 25)
        
        reasons = []
        
        if volatility > 60:
            reasons.append("yüksek volatilite")
        if panic > 60:
            reasons.append("yüksek panik")
        if exposure > 70:
            reasons.append("aşırı pozisyon")
        
        if risk >= 75:
            base = "🚨 Çok yüksek risk!"
        elif risk >= 50:
            base = "⚠️ Orta-yüksek risk"
        elif risk >= 25:
            base = "😐 Düşük-orta risk"
        else:
            base = "✅ Düşük risk"
        
        if reasons:
            base += f" Nedenler: {', '.join(reasons)}"
        
        return base
    
    def _generate_recommendation(self, result: dict, inputs: dict) -> str:
        """Kişiselleştirilmiş öneri oluşturur."""
        decision = result.get('decision_category', 'gozlemle')
        risk_tolerance = inputs.get('user_risk_tolerance', 50)
        exposure = inputs.get('portfolio_exposure', 25)
        position_pct = result.get('position_percentage', 2)
        
        if decision in ['guclu_al', 'al']:
            if exposure > 70:
                return f"⚠️ AL sinyali var ama pozisyonunuz yüksek. Küçük ekleme (max %{position_pct}) düşünün."
            elif risk_tolerance < 35:
                return f"📊 Konservatif profilinize uygun küçük pozisyon (max %{position_pct}) önerilir."
            else:
                return f"🚀 Koşullar uygun! %{position_pct} oranında pozisyon açabilirsiniz."
        
        elif decision in ['guclu_sat', 'sat']:
            if exposure > 50:
                return "📉 Pozisyonunuzun bir kısmını kapatmayı düşünün."
            else:
                return "⚠️ Satış sinyali var. Yeni alım yapmayın."
        
        else:  # gozlemle
            if exposure < 15:
                return "👀 Bekleyin. Daha net sinyaller için izlemeye devam edin."
            else:
                return "✋ Mevcut pozisyonunuzu koruyun, yeni işlem yapmayın."
    
    def get_natural_language_explanation(self, result: dict) -> str:
        """İnsanlar için doğal dil açıklaması üretir."""
        report = self.explain(result)
        
        text = f"""
🎯 KARAR ANALİZİ
{'='*50}

{report.summary}

📊 ANAHTAR FAKTÖRLER
{'-'*30}
"""
        for factor, value, effect in report.key_factors:
            text += f"• {factor}: {value} → {effect}\n"
        
        text += f"""
🔒 RİSK DEĞERLENDİRMESİ
{'-'*30}
{report.risk_reason}

💡 GÜVEN SEVİYESİ
{'-'*30}
{report.confidence_reason}

✨ ÖNERİ
{'-'*30}
{report.recommendation}
"""
        
        return text


if __name__ == "__main__":
    # Test
    from .engine import AdvancedFuzzyTradingEngine
    
    engine = AdvancedFuzzyTradingEngine()
    explainer = FuzzyExplainer()
    
    # Test senaryosu
    result = engine.evaluate(
        volatility=25, rsi=22, sentiment=0.5, panic_level=15,
        trend=60, user_risk_tolerance=50, portfolio_exposure=20
    )
    
    print(explainer.get_natural_language_explanation(result))
