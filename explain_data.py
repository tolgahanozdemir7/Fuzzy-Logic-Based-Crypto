"""Detaylı analiz - değerler nereden geliyor?"""
import sys
sys.path.insert(0, '.')
from src.data.crypto_api import CryptoAPI
from src.data.indicators import TechnicalIndicators

api = CryptoAPI()
ind = TechnicalIndicators()

print('='*60)
print('VERİLER NEREDEN GELİYOR? DETAYLI AÇIKLAMA')
print('='*60)

print('\n=== ETHEREUM VERİ KAYNAKLARI ===')
h = api.get_price_history('ethereum', days=365)
prices = h['price']
volumes = h['volume']

print(f'\n1. FİYAT VERİSİ (CoinGecko API)')
print(f'   Son fiyat: ${prices.iloc[-1]:,.2f}')
print(f'   1 gün önce: ${prices.iloc[-2]:,.2f}')
print(f'   7 gün önce: ${prices.iloc[-7]:,.2f}')

print(f'\n2. RSI HESAPLAMA (14 günlük)')
rsi = ind.calculate_rsi(prices, period=14)
print(f'   RSI = {rsi:.2f}')
print(f'   RSI < 30: Aşırı satım (AL sinyali)')
print(f'   RSI > 70: Aşırı alım (SAT sinyali)')
print(f'   RSI 30-70: Normal bölge (BEKLE)')

print(f'\n3. VOLATİLİTE HESAPLAMA (20 günlük)')
vol = ind.calculate_volatility(prices, period=20)
print(f'   Volatilite = {vol:.2f}%')
print(f'   Formül: 20 günlük getiri standart sapması x 100')

print(f'\n4. TREND HESAPLAMA (EMA Crossover)')
trend = ind.calculate_trend(prices)
print(f'   Trend = {trend:.2f}')
print(f'   > 0: Yükseliş trendi')
print(f'   < 0: Düşüş trendi')

print(f'\n5. PANİK SEVİYESİ (Hacim Analizi)')
print(f'   Son 5 hacim: {[f"${v/1e9:.1f}B" for v in volumes.tail().tolist()]}')
print(f'   20 günlük ortalama hacim: ${volumes.iloc[-20:-1].mean()/1e9:.2f}B')
print(f'   Son hacim: ${volumes.iloc[-1]/1e9:.2f}B')

vol_analysis = ind.calculate_volume_spike(volumes, lookback_period=20)
ratio = vol_analysis['ratio']
panic = vol_analysis['panic_level']
print(f'   Hacim Oranı: {ratio:.2f}x')
print(f'   Panik Seviyesi: {panic:.2f}%')
print(f'   Formül: (oran - 1) * 50 = ({ratio:.2f} - 1) * 50 = {(ratio-1)*50:.1f}%')
print(f'   NOT: Oran 1.0 = normal hacim, 2.0 = 2 kat hacim = %50 panik')

print(f'\n6. KORKU ENDEKSİ (Fear & Greed - Alternative.me API)')
fng = api.get_fear_greed_index()
print(f'   Değer: {fng["value"]}')
print(f'   Sınıf: {fng["value_classification"]}')
print(f'   0-25: Aşırı Korku, 25-45: Korku, 45-55: Nötr, 55-75: Açgözlülük, 75-100: Aşırı Açgözlülük')

print('\n' + '='*60)
print('NEDEN KARAR SKORU HEP 50 CIVARINDA?')
print('='*60)
print('''
RSI şu an {:.1f} → Normal bölgede (30-70 arası)
Volatilite şu an {:.1f}% → Orta seviye
Trend şu an {:.1f} → Zayıf düşüş

BU DEĞERLER = PİYASA BELİRSİZ = GÖZLEMLE (50 puan)

Karar skoru şu durumlarda değişir:
- RSI < 30 ve Trend > 0 → GÜÇLÜ AL (80-100)
- RSI > 70 ve Trend < 0 → GÜÇLÜ SAT (0-20)
- Korku endeksi < 25 ve RSI < 30 → AL fırsatı
'''.format(rsi, vol, trend))

print('\n' + '='*60)
print('SONUÇ')
print('='*60)
print(f'''
Şu anki piyasa durumu:
- RSI: {rsi:.1f} (Normal)
- Volatilite: {vol:.1f}% (Orta)
- Trend: {trend:.1f} (Zayıf düşüş)
- Korku Endeksi: {fng["value"]} ({fng["value_classification"]})
- Panik: {panic:.1f}% (Düşük - hacim normal)

Bu veriler GERÇEK ve API'lerden geliyor!
Panik 0% çünkü hacim aniden artmadı.
Karar 50 çünkü RSI normal bölgede.
''')
