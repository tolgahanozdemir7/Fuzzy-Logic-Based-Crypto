"""
Bulanık Mantık Modülü

Bu modül, kripto al/sat kararları için bulanık mantık tabanlı
çıkarım sistemini içerir.

Kullanım:
    from src.fuzzy import AdvancedFuzzyTradingEngine
    
    engine = AdvancedFuzzyTradingEngine()
    result = engine.evaluate(
        volatility=35, rsi=28, sentiment=0.4, panic_level=20,
        trend=45, user_risk_tolerance=50, portfolio_exposure=30
    )
"""

from .variables import AdvancedFuzzyVariables, FuzzyVariables
from .rules import AdvancedFuzzyRules, FuzzyRules
from .engine import AdvancedFuzzyTradingEngine, FuzzyTradingEngine, run_test_scenarios
from .explainer import FuzzyExplainer, ExplanationReport

__all__ = [
    # Variables
    'AdvancedFuzzyVariables', 'FuzzyVariables',
    
    # Rules
    'AdvancedFuzzyRules', 'FuzzyRules',
    
    # Engine
    'AdvancedFuzzyTradingEngine', 'FuzzyTradingEngine',
    'run_test_scenarios',
    
    # Explainer
    'FuzzyExplainer', 'ExplanationReport'
]
