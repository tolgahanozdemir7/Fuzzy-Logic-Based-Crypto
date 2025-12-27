"""
Entegrasyon Testi - Tüm Sistem
Tüm bileşenlerin birlikte çalıştığını doğrular
"""
import sys
sys.path.insert(0, '.')

print("="*70)
print("FUZZY LOGIC CRYPTO TRADING SYSTEM - INTEGRATION TEST")
print("="*70)

# Test 1: Data Layer
print("\n[1/5] Testing Data Layer...")
try:
    from src.data import CryptoAPI, TechnicalIndicators
    api = CryptoAPI()
    ind = TechnicalIndicators()
    
    # Veri çek
    history = api.get_price_history('bitcoin', days=30)
    prices = history['price']
    volumes = history['volume']
    
    # Fear & Greed
    fng = api.get_fear_greed_index()
    
    print(f"  ✅ CryptoAPI: {len(history)} rows")
    print(f"  ✅ Fear & Greed: {fng['value']} ({fng['value_classification']})")
except Exception as e:
    print(f"  ❌ Error: {e}")
    sys.exit(1)

# Test 2: Indicators
print("\n[2/5] Testing Indicators...")
try:
    rsi = ind.calculate_rsi(prices)
    vol = ind.calculate_volatility(prices)
    trend = ind.calculate_trend(prices)
    vol_analysis = ind.calculate_volume_spike(volumes)
    
    print(f"  ✅ RSI: {rsi:.2f}")
    print(f"  ✅ Volatility: {vol:.2f}%")
    print(f"  ✅ Trend: {trend:.2f}")
    print(f"  ✅ Panic: {vol_analysis['panic_level']:.2f}%")
except Exception as e:
    print(f"  ❌ Error: {e}")
    sys.exit(1)

# Test 3: Fuzzy Variables
print("\n[3/5] Testing Fuzzy Variables...")
try:
    from src.fuzzy import AdvancedFuzzyVariables
    variables = AdvancedFuzzyVariables()
    
    input_count = variables.get_input_count()
    output_count = variables.get_output_count()
    
    print(f"  ✅ Input variables: {input_count}")
    print(f"  ✅ Output variables: {output_count}")
    
    if input_count != 7:
        print(f"  ❌ Expected 7 inputs, got {input_count}")
        sys.exit(1)
    if output_count != 4:
        print(f"  ❌ Expected 4 outputs, got {output_count}")
        sys.exit(1)
except Exception as e:
    print(f"  ❌ Error: {e}")
    sys.exit(1)

# Test 4: Fuzzy Rules & Engine
print("\n[4/5] Testing Fuzzy Engine...")
try:
    from src.fuzzy import AdvancedFuzzyTradingEngine
    engine = AdvancedFuzzyTradingEngine()
    
    rule_count = engine.get_rule_count()
    print(f"  ✅ Rules: {rule_count}")
    
    if rule_count != 59:
        print(f"  ⚠️  Expected 59 rules, got {rule_count}")
    
    # Normalize FNG
    sentiment = (fng['value'] - 50) / 50
    
    # Run engine
    result = engine.evaluate(
        volatility=vol,
        rsi=rsi,
        sentiment=sentiment,
        panic_level=vol_analysis['panic_level'],
        trend=trend,
        user_risk_tolerance=50,
        portfolio_exposure=25
    )
    
    print(f"  ✅ Decision: {result['decision']}")
    print(f"  ✅ Risk: {result['risk']}")
    print(f"  ✅ Position: {result['position_size']}")
    print(f"  ✅ Confidence: {result['confidence']}")
except Exception as e:
    print(f"  ❌ Error: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

# Test 5: Data Flow Validation
print("\n[5/5] Validating Data Flow...")
try:
    # Check all inputs present
    required_inputs = ['volatility', 'rsi', 'sentiment', 'panic_level', 'trend', 
                      'user_risk_tolerance', 'portfolio_exposure']
    inputs = result.get('inputs', {})
    
    for inp in required_inputs:
        if inp not in inputs:
            print(f"  ❌ Missing input: {inp}")
            sys.exit(1)
    
    print(f"  ✅ All 7 inputs present")
    
    # Check all outputs present
    required_outputs = ['decision', 'risk', 'position_size', 'confidence']
    for out in required_outputs:
        if out not in result:
            print(f"  ❌ Missing output: {out}")
            sys.exit(1)
    
    print(f"  ✅ All 4 outputs present")
    
    # Check ranges
    if not (0 <= result['decision_score'] <= 100):
        print(f"  ❌ Decision score out of range: {result['decision_score']}")
        sys.exit(1)
    
    print(f"  ✅ Output ranges valid")
    
except Exception as e:
    print(f"  ❌ Error: {e}")
    sys.exit(1)

# Success!
print("\n" + "="*70)
print("✅ ALL INTEGRATION TESTS PASSED!")
print("="*70)
print(f"""
System Summary:
- Data Sources: CoinGecko API + Alternative.me (Fear & Greed)
- Inputs: 7 (RSI, Volatility, Trend, Sentiment/FNG, Panic, Risk Tol, Exposure)
- Outputs: 4 (Decision, Risk, Position, Confidence)
- Rules: {rule_count}
- Current Decision: {result['decision']} (Score: {result['decision_score']:.1f}/100)

Integration Status: 100% ✅
""")
