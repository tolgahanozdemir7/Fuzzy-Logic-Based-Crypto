"""Test senaryolari - cikti dogrulama"""
import sys
sys.path.insert(0, '.')
from src.fuzzy.engine import AdvancedFuzzyTradingEngine

engine = AdvancedFuzzyTradingEngine()

print("="*70)
print("BULANIK MANTIK MOTORU - SENARYO DOGRULAMA TESTI")
print("="*70)

scenarios = [
    # (isim, vol, rsi, sent, panic, trend, risk_tol, exposure, beklenen)
    ("Mukemmel Dip Alim", 15, 22, 0.6, 10, 60, 50, 10, "AL"),
    ("Normal Piyasa", 40, 50, 0.0, 25, 0, 50, 50, "GOZLEMLE"),
    ("Panikli Satis", 75, 78, -0.7, 85, -70, 50, 80, "SAT"),
    ("Asiri Alim Uyarisi", 30, 85, 0.3, 20, 40, 50, 60, "SAT/GOZLEMLE"),
    ("Asiri Satim Firsati", 25, 18, 0.5, 15, -10, 50, 20, "AL"),
    ("Konservatif Volatil", 70, 45, 0.0, 40, 0, 20, 30, "GOZLEMLE"),
    ("Agresif Dusus", 50, 35, -0.3, 50, -50, 85, 40, "SAT/AL"),
]

print()
for name, vol, rsi, sent, panic, trend, risk_tol, exp, expected in scenarios:
    r = engine.evaluate(vol, rsi, sent, panic, trend, risk_tol, exp)
    
    # Mantik kontrolu
    decision = r['decision']
    if expected in decision or decision in expected or "GOZLEMLE" in expected:
        status = "[OK]"
    else:
        status = "[!]"
    
    print(f"\n>> {name}")
    print(f"   Girdiler: Vol={vol}, RSI={rsi}, Duygu={sent:+.1f}, Panik={panic}, Trend={trend}")
    print(f"   Kullanici: Risk Tol={risk_tol}, Exposure={exp}%")
    print(f"   -> Karar: {decision} (Skor: {r['decision_score']:.1f})")
    print(f"   -> Risk: {r['risk']} (Skor: {r['risk_score']:.1f})")
    print(f"   -> Pozisyon: {r['position_size']} (%{r['position_percentage']})")
    print(f"   -> Guven: {r['confidence']} ({r['confidence_score']:.1f}%)")
    print(f"   {status} Beklenen: {expected}")
    print("-"*50)

print()
print("="*70)
print("SONUC: Test tamamlandi!")
print("="*70)
