"""Veri kontrol scripti"""
import sys
sys.path.insert(0, '.')
from src.data.crypto_api import CryptoAPI
from src.data.indicators import TechnicalIndicators

api = CryptoAPI()
ind = TechnicalIndicators()

# Bitcoin verisi çek
print('=== VERI KONTROL ===')
history = api.get_price_history('bitcoin', days=30)
print(f'Price count: {len(history)}')
print(f'Columns: {history.columns.tolist()}')

if 'volume' in history.columns:
    volumes = history['volume']
    print(f'Volume sum: {volumes.sum():,.0f}')
    print(f'Last 5 volumes: {list(volumes.tail())}')
    
    # Panic level hesapla
    vol_analysis = ind.calculate_volume_spike(volumes, lookback_period=20)
    print(f'Volume ratio: {vol_analysis["ratio"]}')
    print(f'Panic level: {vol_analysis["panic_level"]}')
else:
    print('Volume column missing!')

# RSI ve Volatilite
prices = history['price']
rsi = ind.calculate_rsi(prices)
vol = ind.calculate_volatility(prices)
trend = ind.calculate_trend(prices)

print(f'RSI: {rsi}')
print(f'Volatility: {vol}')
print(f'Trend: {trend}')

# Fear & Greed
fng = api.get_fear_greed_index()
print(f'Fear & Greed: {fng["value"]} - {fng["value_classification"]}')
