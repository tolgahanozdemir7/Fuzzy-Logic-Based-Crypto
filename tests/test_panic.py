"""Test kapsamlı panik hesaplama"""
import sys
sys.path.insert(0, '.')

from src.data.crypto_api import CryptoAPI
from src.data.indicators import TechnicalIndicators

api = CryptoAPI()
ind = TechnicalIndicators()

print("="*70)
print("KAPSAMLI PANİK SEVİYESİ TESTİ")
print("="*70)

# Bitcoin verisi
history = api.get_price_history('bitcoin', days=30)
prices = history['price']
volumes = history['volume']

# Fear & Greed
fng = api.get_fear_greed_index()

print(f"\nPiyasa Durumu:")
print(f"  Korku Endeksi: {fng['value']} ({fng['value_classification']})")
print(f"  Son Fiyat: ${prices.iloc[-1]:,.2f}")
print(f"  24h Değişim: {((prices.iloc[-1]/prices.iloc[-2])-1)*100:.2f}%")
print(f"  7d Değişim: {((prices.iloc[-1]/prices.iloc[-7])-1)*100:.2f}%")

# Kapsamlı panik hesapla
panic = ind.calculate_comprehensive_panic(
    prices=prices,
    volumes=volumes,
    fear_greed_index=fng['value']
)

print(f"\n{'='*70}")
print(f"KAPSAMLI PANİK ANALİZİ")
print(f"{'='*70}")
print(f"\n🎯 GENEL PANİK SEVİYESİ: {panic['panic_level']:.1f}%")

print(f"\n📊 Bileşenler:")
print(f"  • Hacim Panik:      {panic['volume_panic']:.1f}% (Ağırlık: {panic['breakdown'].get('volume', '0%')})")
print(f"  • Fiyat Panik:      {panic['price_panic']:.1f}% (Ağırlık: {panic['breakdown'].get('price', '0%')})")
print(f"  • Volatilite Panik: {panic['volatility_panic']:.1f}% (Ağırlık: {panic['breakdown'].get('volatility', '0%')})")
print(f"  • RSI Panik:        {panic['rsi_panic']:.1f}% (Ağırlık: {panic['breakdown'].get('rsi', '0%')})")
print(f"  • Korku End. Panik: {panic['fear_panic']:.1f}% (Ağırlık: {panic['breakdown'].get('fear', '0%')})")

print(f"\n💡 Yorumlama:")
if panic['panic_level'] < 20:
    print("  ✅ Düşük panik - Piyasa sakin")
elif panic['panic_level'] < 50:
    print("  ⚠️  Orta panik - Dikkatli olun")
elif panic['panic_level'] < 75:
    print("  🔴 Yüksek panik - Risk yönetimi önemli")
else:
    print("  🚨 Ekstrem panik - Kapitülasyon sinyali")

print(f"\n{'='*70}")
