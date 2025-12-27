"""Test 365 gun verisi"""
import sys
sys.path.insert(0, '.')
from src.data.crypto_api import CryptoAPI
from src.data.indicators import TechnicalIndicators
from src.fuzzy.engine import AdvancedFuzzyTradingEngine
import math

api = CryptoAPI()
ind = TechnicalIndicators()
engine = AdvancedFuzzyTradingEngine()

print('=== TEST 365 GUN ===')
history = api.get_price_history('bitcoin', days=365)
prices = history['price']
volumes = history['volume']

print(f'Data rows: {len(history)}')

rsi = ind.calculate_rsi(prices)
vol = ind.calculate_volatility(prices)
trend = ind.calculate_trend(prices)
vol_analysis = ind.calculate_volume_spike(volumes, lookback_period=20)

print(f'RSI: {rsi}')
print(f'Vol: {vol}')
print(f'Trend: {trend}')
print(f'Panic: {vol_analysis["panic_level"]}')

# Engine test
print('\n=== ENGINE TEST ===')
result = engine.evaluate(
    volatility=vol,
    rsi=rsi,
    sentiment=0.0,
    panic_level=vol_analysis['panic_level'],
    trend=trend,
    user_risk_tolerance=50,
    portfolio_exposure=25
)
print(f'Decision: {result["decision"]}')
print(f'Risk: {result["risk"]}')
print(f'Confidence: {result["confidence"]}')
