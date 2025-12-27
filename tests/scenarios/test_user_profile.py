"""
Karar Skoru Senaryoları - Kullanıcı Profili Etkisi

Bu script, farklı kullanıcı profili ayarlarının karar skorunu
nasıl etkilediğini gösterir.
"""
import sys
sys.path.insert(0, '.')

from src.data.crypto_api import CryptoAPI
from src.data.indicators import TechnicalIndicators
from src.fuzzy.engine import AdvancedFuzzyTradingEngine

# Veri çek
api = CryptoAPI()
ind = TechnicalIndicators()
engine = AdvancedFuzzyTradingEngine()

print("="*80)
print("KARAR SKORU SENARYOLARI - KULLANICI PROFİLİ ETKİSİ")
print("="*80)

# Gerçek piyasa verisi
history = api.get_price_history('bitcoin', days=30)
prices = history['price']
volumes = history['volume']

rsi = ind.calculate_rsi(prices)
vol = ind.calculate_volatility(prices)
trend = ind.calculate_trend(prices)
vol_analysis = ind.calculate_volume_spike(volumes)
fng = api.get_fear_greed_index()
sentiment = (fng['value'] - 50) / 50

print(f"\nMevcut Piyasa Durumu:")
print(f"  RSI: {rsi:.1f}")
print(f"  Volatilite: {vol:.1f}%")
print(f"  Trend: {trend:.1f}")
print(f"  Korku Endeksi: {fng['value']} ({fng['value_classification']})")
print(f"  Panik: {vol_analysis['panic_level']:.1f}%")

print("\n" + "="*80)
print("SENARYO TESTLERİ")
print("="*80)

scenarios = [
    {
        'name': '🔴 GÜÇLÜ SAT Sinyali (Skor: 0-20)',
        'risk_tol': 20,  # Konservatif
        'exposure': 90,  # Çok yüksek pozisyon
        'description': 'Konservatif yatırımcı + Aşırı yüksek pozisyon = Risk azaltma'
    },
    {
        'name': '🟡 GÖZLEMLE (Skor: 40-60)',
        'risk_tol': 50,  # Dengeli
        'exposure': 25,  # Normal pozisyon
        'description': 'Dengeli profil + Normal pozisyon = Bekle'
    },
    {
        'name': '🟢 AL Sinyali (Skor: 60-75)',
        'risk_tol': 80,  # Agresif
        'exposure': 10,  # Düşük pozisyon
        'description': 'Agresif yatırımcı + Düşük pozisyon = Alım fırsatı'
    },
    {
        'name': '🚀 GÜÇLÜ AL Sinyali (Skor: 80-100)',
        'risk_tol': 90,  # Çok agresif
        'exposure': 5,   # Çok düşük pozisyon
        'description': 'Çok agresif + Boş portföy = Maksimum alım'
    },
]

for scenario in scenarios:
    print(f"\n{scenario['name']}")
    print(f"  Açıklama: {scenario['description']}")
    print(f"  Risk Toleransı: {scenario['risk_tol']}")
    print(f"  Portföy Durumu: {scenario['exposure']}%")
    
    result = engine.evaluate(
        volatility=vol,
        rsi=rsi,
        sentiment=sentiment,
        panic_level=vol_analysis['panic_level'],
        trend=trend,
        user_risk_tolerance=scenario['risk_tol'],
        portfolio_exposure=scenario['exposure']
    )
    
    print(f"  ➜ Karar: {result['decision']} (Skor: {result['decision_score']:.1f}/100)")
    print(f"  ➜ Risk: {result['risk']}")
    print(f"  ➜ Pozisyon: {result['position_size']} (%{result['position_percentage']})")
    print(f"  ➜ Güven: {result['confidence']}")

print("\n" + "="*80)
print("KULLANICI PROFİLİ REHBERİ")
print("="*80)

print("""
📊 KARAR SKORUNU ARTIRMAK İÇİN (AL yönünde, 60-100):
   ✅ Risk Toleransı: 70-100 (Agresif)
   ✅ Portföy Durumu: 0-30% (Düşük pozisyon - alım için yer var)
   
   Mantık: Agresif yatırımcı + boş portföy = Alım fırsatı değerlendir

📊 KARAR SKORUNU AZALTMAK İÇİN (SAT yönünde, 0-40):
   ✅ Risk Toleransı: 0-30 (Konservatif)
   ✅ Portföy Durumu: 70-100% (Yüksek pozisyon - risk azaltma gerekli)
   
   Mantık: Konservatif yatırımcı + dolu portföy = Risk azalt

📊 NÖTR TUTMAK İÇİN (GÖZLEMLE, 40-60):
   ✅ Risk Toleransı: 40-60 (Dengeli)
   ✅ Portföy Durumu: 30-60% (Orta pozisyon)
   
   Mantık: Dengeli profil + normal pozisyon = Bekle

🎯 ÖNEMLİ NOTLAR:
   • Piyasa koşulları da etkiler (RSI, Trend, Korku Endeksi)
   • Aşırı değerler (RSI<30 veya >70) profili geçersiz kılabilir
   • Korku Endeksi çok düşükse (< 25), agresif profil daha etkili
   • Trend güçlüyse, profil etkisi azalır

🔧 DASHBOARD'DA DENEMEK İÇİN:
   1. "ANALİZ YAP" butonuna tıkla
   2. Risk Toleransı slider'ını değiştir (0-100)
   3. Portföy Durumu slider'ını değiştir (0-100)
   4. Karar skorunun anında değiştiğini gör!

💡 İPUCU:
   • Skor 80+ için: Risk Tol = 90, Exposure = 5
   • Skor 20- için: Risk Tol = 10, Exposure = 95
""")
