"""
Bulanık Mantık Motoru Testleri

Bu modül, FuzzyTradingEngine sınıfının birim testlerini içerir.

Çalıştırma:
    pytest tests/test_fuzzy_engine.py -v
"""

import pytest
import sys
import os

# Proje kök dizinini path'e ekle
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

from src.fuzzy.engine import FuzzyTradingEngine
from src.fuzzy.variables import FuzzyVariables
from src.fuzzy.rules import FuzzyRules


class TestFuzzyVariables:
    """FuzzyVariables sınıfı için testler."""
    
    def setup_method(self):
        """Her test öncesi çalışır."""
        self.variables = FuzzyVariables()
    
    def test_variables_created(self):
        """Tüm değişkenlerin oluşturulduğunu kontrol eder."""
        assert self.variables.volatility is not None
        assert self.variables.rsi is not None
        assert self.variables.sentiment is not None
        assert self.variables.panic is not None
        assert self.variables.decision is not None
        assert self.variables.risk is not None
    
    def test_volatility_range(self):
        """Volatilite değişkeninin aralığını kontrol eder."""
        assert self.variables.volatility.universe.min() == 0
        assert self.variables.volatility.universe.max() == 100
    
    def test_rsi_range(self):
        """RSI değişkeninin aralığını kontrol eder."""
        assert self.variables.rsi.universe.min() == 0
        assert self.variables.rsi.universe.max() == 100
    
    def test_sentiment_range(self):
        """Duygu değişkeninin aralığını kontrol eder."""
        assert self.variables.sentiment.universe.min() == -1
        assert abs(self.variables.sentiment.universe.max() - 1) < 0.001  # Float hassasiyeti
    
    def test_panic_range(self):
        """Panik değişkeninin aralığını kontrol eder."""
        assert self.variables.panic.universe.min() == 0
        assert self.variables.panic.universe.max() == 100
    
    def test_membership_info(self):
        """Üyelik bilgilerinin döndürüldüğünü kontrol eder."""
        info = self.variables.get_membership_info()
        
        assert 'volatility' in info
        assert 'rsi' in info
        assert 'sentiment' in info
        assert 'panic' in info
        assert 'decision' in info
        assert 'risk' in info


class TestFuzzyRules:
    """FuzzyRules sınıfı için testler."""
    
    def setup_method(self):
        """Her test öncesi çalışır."""
        self.rules = FuzzyRules()
    
    def test_rules_created(self):
        """Kuralların oluşturulduğunu kontrol eder."""
        assert len(self.rules.rules) > 0
    
    def test_rule_count(self):
        """Kural sayısını kontrol eder."""
        assert self.rules.get_rule_count() == 67  # Beklenen kural sayısı (59 + 8 user-priority)
    
    def test_control_system_created(self):
        """Kontrol sisteminin oluşturulduğunu kontrol eder."""
        assert self.rules.control_system is not None
    
    def test_rules_description(self):
        """Kural açıklamalarını kontrol eder."""
        descriptions = self.rules.get_rules_description()
        assert len(descriptions) >= 18  # En az 18 açıklama


class TestFuzzyTradingEngine:
    """FuzzyTradingEngine sınıfı için testler."""
    
    def setup_method(self):
        """Her test öncesi çalışır."""
        self.engine = FuzzyTradingEngine()
    
    def test_engine_created(self):
        """Motorun oluşturulduğunu kontrol eder."""
        assert self.engine is not None
        assert self.engine.variables is not None
        assert self.engine.fuzzy_rules is not None
    
    def test_evaluate_returns_dict(self):
        """evaluate() metodunun sözlük döndürdüğünü kontrol eder."""
        result = self.engine.evaluate(
            volatility=50,
            rsi=50,
            sentiment=0,
            panic_level=50
        )
        
        assert isinstance(result, dict)
    
    def test_evaluate_has_required_keys(self):
        """Sonuçta gerekli anahtarların olduğunu kontrol eder."""
        result = self.engine.evaluate(50, 50, 0, 50)
        
        required_keys = [
            'decision', 'decision_score', 'decision_category', 'decision_emoji',
            'risk', 'risk_score', 'risk_category', 'risk_emoji',
            'inputs', 'membership_degrees', 'confidence', 'active_rules'
        ]
        
        for key in required_keys:
            assert key in result, f"'{key}' anahtarı sonuçta yok"
    
    def test_decision_score_range(self):
        """Karar skorunun geçerli aralıkta olduğunu kontrol eder."""
        result = self.engine.evaluate(50, 50, 0, 50)
        
        assert 0 <= result['decision_score'] <= 100
    
    def test_risk_score_range(self):
        """Risk skorunun geçerli aralıkta olduğunu kontrol eder."""
        result = self.engine.evaluate(50, 50, 0, 50)
        
        assert 0 <= result['risk_score'] <= 100
    
    def test_confidence_range(self):
        """Güven değerinin geçerli aralıkta olduğunu kontrol eder."""
        result = self.engine.evaluate(50, 50, 0, 50)
        
        assert 0 <= result['confidence_score'] <= 100  # confidence_score kullan
    
    def test_low_rsi_positive_sentiment_suggests_buy(self):
        """Düşük RSI + pozitif duygu = AL sinyali."""
        result = self.engine.evaluate(
            volatility=20,
            rsi=25,
            sentiment=0.5,
            panic_level=10
        )
        
        assert result['decision'] in ['AL', 'GÜÇLÜ AL']
    
    def test_high_rsi_negative_sentiment_suggests_sell(self):
        """Yüksek RSI + negatif duygu = SAT sinyali."""
        result = self.engine.evaluate(
            volatility=60,
            rsi=80,
            sentiment=-0.5,
            panic_level=70
        )
        
        assert result['decision'] in ['SAT', 'GÜÇLÜ SAT']
    
    def test_neutral_conditions_suggests_observe(self):
        """Nötr koşullar = GÖZLEMLE."""
        result = self.engine.evaluate(
            volatility=40,
            rsi=50,
            sentiment=0,
            panic_level=30
        )
        
        # Nötr koşullarda karar skoru ortaya yakın olmalı
        assert 30 <= result['decision_score'] <= 70
    
    def test_high_panic_increases_risk(self):
        """Yüksek panik = Yüksek risk."""
        low_panic_result = self.engine.evaluate(50, 50, 0, 10)
        high_panic_result = self.engine.evaluate(50, 50, 0, 90)
        
        # Yüksek panik daha yüksek veya eşit risk üretmeli
        assert high_panic_result['risk_score'] >= low_panic_result['risk_score']
    
    def test_invalid_volatility_raises_error(self):
        """Geçersiz volatilite değeri hata vermeli."""
        with pytest.raises(ValueError):
            self.engine.evaluate(-10, 50, 0, 50)
        
        with pytest.raises(ValueError):
            self.engine.evaluate(150, 50, 0, 50)
    
    def test_invalid_rsi_raises_error(self):
        """Geçersiz RSI değeri hata vermeli."""
        with pytest.raises(ValueError):
            self.engine.evaluate(50, -10, 0, 50)
        
        with pytest.raises(ValueError):
            self.engine.evaluate(50, 150, 0, 50)
    
    def test_invalid_sentiment_raises_error(self):
        """Geçersiz duygu değeri hata vermeli."""
        with pytest.raises(ValueError):
            self.engine.evaluate(50, 50, -2, 50)
        
        with pytest.raises(ValueError):
            self.engine.evaluate(50, 50, 2, 50)
    
    def test_invalid_panic_raises_error(self):
        """Geçersiz panik değeri hata vermeli."""
        with pytest.raises(ValueError):
            self.engine.evaluate(50, 50, 0, -10)
        
        with pytest.raises(ValueError):
            self.engine.evaluate(50, 50, 0, 150)
    
    def test_extreme_buy_scenario(self):
        """Ekstrem alım senaryosu."""
        result = self.engine.evaluate(
            volatility=10,
            rsi=15,
            sentiment=0.8,
            panic_level=5
        )
        
        assert result['decision'] in ['GÜÇLÜ AL', 'AL']
        assert result['risk'] in ['DÜŞÜK', 'ÇOK DÜŞÜK']
    
    def test_extreme_sell_scenario(self):
        """Ekstrem satış senaryosu."""
        result = self.engine.evaluate(
            volatility=90,
            rsi=90,
            sentiment=-0.9,
            panic_level=95
        )
        
        assert result['decision'] in ['SAT', 'GÜÇLÜ SAT']
        assert result['risk'] in ['YÜKSEK', 'ÇOK YÜKSEK']
    
    def test_recommendation_text_not_empty(self):
        """Öneri metninin boş olmadığını kontrol eder."""
        result = self.engine.evaluate(50, 50, 0, 50)
        text = self.engine.get_recommendation_text(result)
        
        assert len(text) > 0
        assert result['decision'] in text
    
    def test_rule_count(self):
        """Kural sayısını kontrol eder."""
        assert self.engine.get_rule_count() == 67
    
    def test_get_variables(self):
        """Değişkenlerin döndürüldüğünü kontrol eder."""
        variables = self.engine.get_variables()
        
        assert isinstance(variables, FuzzyVariables)


class TestEdgeCases:
    """Sınır durumları için testler."""
    
    def setup_method(self):
        self.engine = FuzzyTradingEngine()
    
    def test_minimum_values(self):
        """Minimum değerler ile çalışır."""
        result = self.engine.evaluate(0, 0, -1, 0)
        
        assert result is not None
        assert 'decision' in result
    
    def test_maximum_values(self):
        """Maksimum değerler ile çalışır."""
        result = self.engine.evaluate(100, 100, 1, 100)
        
        assert result is not None
        assert 'decision' in result
    
    def test_boundary_values(self):
        """Sınır değerleri test eder."""
        # RSI sınırları
        result_rsi_30 = self.engine.evaluate(50, 30, 0, 50)
        result_rsi_70 = self.engine.evaluate(50, 70, 0, 50)
        
        assert result_rsi_30 is not None
        assert result_rsi_70 is not None
    
    def test_repeated_evaluations_consistent(self):
        """Tekrarlanan değerlendirmelerin tutarlı olduğunu kontrol eder."""
        params = (35, 45, 0.2, 30)
        
        result1 = self.engine.evaluate(*params)
        result2 = self.engine.evaluate(*params)
        
        assert result1['decision_score'] == result2['decision_score']
        assert result1['risk_score'] == result2['risk_score']


if __name__ == "__main__":
    pytest.main([__file__, '-v'])
