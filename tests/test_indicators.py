"""
Teknik Göstergeler Testleri

Bu modül, TechnicalIndicators sınıfının birim testlerini içerir.

Çalıştırma:
    pytest tests/test_indicators.py -v
"""

import pytest
import numpy as np
import pandas as pd
import sys
import os

# Proje kök dizinini path'e ekle
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

from src.data.indicators import TechnicalIndicators


class TestRSI:
    """RSI hesaplama testleri."""
    
    def setup_method(self):
        self.indicators = TechnicalIndicators()
    
    def test_rsi_returns_float(self):
        """RSI'ın float döndürdüğünü kontrol eder."""
        prices = pd.Series(np.random.uniform(90, 110, 50))
        rsi = self.indicators.calculate_rsi(prices)
        
        assert isinstance(rsi, float)
    
    def test_rsi_range(self):
        """RSI'ın 0-100 arasında olduğunu kontrol eder."""
        prices = pd.Series(np.random.uniform(90, 110, 50))
        rsi = self.indicators.calculate_rsi(prices)
        
        assert 0 <= rsi <= 100
    
    def test_rsi_uptrend(self):
        """Yükseliş trendinde RSI'ın yüksek olduğunu kontrol eder."""
        prices = pd.Series(range(100, 150))  # Sürekli yükseliş
        rsi = self.indicators.calculate_rsi(prices)
        
        assert rsi > 60  # Yükseliş trendinde RSI > 60 olmalı
    
    def test_rsi_downtrend(self):
        """Düşüş trendinde RSI'ın düşük olduğunu kontrol eder."""
        prices = pd.Series(range(150, 100, -1))  # Sürekli düşüş
        rsi = self.indicators.calculate_rsi(prices)
        
        assert rsi < 40  # Düşüş trendinde RSI < 40 olmalı
    
    def test_rsi_with_list(self):
        """Liste ile RSI hesaplar."""
        prices = list(range(100, 150))
        rsi = self.indicators.calculate_rsi(prices)
        
        assert isinstance(rsi, float)
    
    def test_rsi_with_numpy(self):
        """NumPy array ile RSI hesaplar."""
        prices = np.array(range(100, 150))
        rsi = self.indicators.calculate_rsi(prices)
        
        assert isinstance(rsi, float)
    
    def test_rsi_insufficient_data(self):
        """Yetersiz veri ile varsayılan değer döndürür."""
        prices = pd.Series([100, 101, 102])  # 3 veri noktası
        rsi = self.indicators.calculate_rsi(prices, period=14)
        
        assert rsi == 50.0  # Varsayılan değer


class TestVolatility:
    """Volatilite hesaplama testleri."""
    
    def setup_method(self):
        self.indicators = TechnicalIndicators()
    
    def test_volatility_returns_float(self):
        """Volatilitenin float döndürdüğünü kontrol eder."""
        prices = pd.Series(np.random.uniform(90, 110, 50))
        volatility = self.indicators.calculate_volatility(prices)
        
        assert isinstance(volatility, float)
    
    def test_volatility_range(self):
        """Volatilitenin 0-100 arasında olduğunu kontrol eder."""
        prices = pd.Series(np.random.uniform(90, 110, 50))
        volatility = self.indicators.calculate_volatility(prices)
        
        assert 0 <= volatility <= 100
    
    def test_low_volatility(self):
        """Sabit fiyatlarda düşük volatilite."""
        prices = pd.Series([100] * 30)  # Sabit fiyat
        volatility = self.indicators.calculate_volatility(prices)
        
        assert volatility < 5  # Çok düşük volatilite
    
    def test_high_volatility(self):
        """Dalgalı fiyatlarda yüksek volatilite."""
        # Yüksek dalgalı fiyatlar
        prices = pd.Series([100, 110, 90, 115, 85] * 10)
        volatility = self.indicators.calculate_volatility(prices)
        
        assert volatility > 30  # Yüksek volatilite


class TestVolumeSpike:
    """Hacim sıçraması testleri."""
    
    def setup_method(self):
        self.indicators = TechnicalIndicators()
    
    def test_volume_spike_returns_dict(self):
        """volume_spike'ın dict döndürdüğünü kontrol eder."""
        volumes = pd.Series(np.random.uniform(1e6, 2e6, 30))
        result = self.indicators.calculate_volume_spike(volumes)
        
        assert isinstance(result, dict)
    
    def test_volume_spike_keys(self):
        """Sonuçta gerekli anahtarların olduğunu kontrol eder."""
        volumes = pd.Series(np.random.uniform(1e6, 2e6, 30))
        result = self.indicators.calculate_volume_spike(volumes)
        
        assert 'current_volume' in result
        assert 'average_volume' in result
        assert 'ratio' in result
        assert 'panic_level' in result
    
    def test_volume_spike_detection(self):
        """Hacim sıçramasının tespit edildiğini kontrol eder."""
        volumes = [1e6] * 29 + [3e6]  # Son gün 3x hacim
        result = self.indicators.calculate_volume_spike(pd.Series(volumes))
        
        assert result['ratio'] > 2.5  # 2.5x'den fazla
        assert result['panic_level'] > 50  # Yüksek panik
    
    def test_normal_volume(self):
        """Normal hacimde düşük panik."""
        volumes = pd.Series([1e6] * 30)  # Sabit hacim
        result = self.indicators.calculate_volume_spike(volumes)
        
        assert 0.9 <= result['ratio'] <= 1.1
        assert result['panic_level'] < 20


class TestBollingerBands:
    """Bollinger Bantları testleri."""
    
    def setup_method(self):
        self.indicators = TechnicalIndicators()
    
    def test_bollinger_returns_dict(self):
        """Bollinger bantlarının dict döndürdüğünü kontrol eder."""
        prices = pd.Series(np.random.uniform(90, 110, 50))
        result = self.indicators.calculate_bollinger_bands(prices)
        
        assert isinstance(result, dict)
    
    def test_bollinger_keys(self):
        """Gerekli anahtarların olduğunu kontrol eder."""
        prices = pd.Series(np.random.uniform(90, 110, 50))
        result = self.indicators.calculate_bollinger_bands(prices)
        
        assert 'upper' in result
        assert 'middle' in result
        assert 'lower' in result
        assert 'bandwidth' in result
        assert 'position' in result
    
    def test_bollinger_band_order(self):
        """Bantların sırasını kontrol eder."""
        prices = pd.Series(np.random.uniform(90, 110, 50))
        result = self.indicators.calculate_bollinger_bands(prices)
        
        assert result['upper'] > result['middle'] > result['lower']


class TestMACD:
    """MACD testleri."""
    
    def setup_method(self):
        self.indicators = TechnicalIndicators()
    
    def test_macd_returns_dict(self):
        """MACD'nin dict döndürdüğünü kontrol eder."""
        prices = pd.Series(np.random.uniform(90, 110, 50))
        result = self.indicators.calculate_macd(prices)
        
        assert isinstance(result, dict)
    
    def test_macd_keys(self):
        """Gerekli anahtarların olduğunu kontrol eder."""
        prices = pd.Series(np.random.uniform(90, 110, 50))
        result = self.indicators.calculate_macd(prices)
        
        assert 'macd' in result
        assert 'signal' in result
        assert 'histogram' in result
        assert 'trend' in result
    
    def test_macd_trend_values(self):
        """Trend değerlerinin geçerli olduğunu kontrol eder."""
        prices = pd.Series(np.random.uniform(90, 110, 50))
        result = self.indicators.calculate_macd(prices)
        
        assert result['trend'] in ['bullish', 'bearish', 'neutral']


class TestMarketSummary:
    """Piyasa özeti testleri."""
    
    def setup_method(self):
        self.indicators = TechnicalIndicators()
    
    def test_summary_returns_dict(self):
        """Özetin dict döndürdüğünü kontrol eder."""
        prices = pd.Series(np.random.uniform(90, 110, 50))
        result = self.indicators.get_market_summary(prices)
        
        assert isinstance(result, dict)
    
    def test_summary_has_all_indicators(self):
        """Özetin tüm göstergeleri içerdiğini kontrol eder."""
        prices = pd.Series(np.random.uniform(90, 110, 50))
        result = self.indicators.get_market_summary(prices)
        
        assert 'rsi' in result
        assert 'volatility' in result
        assert 'sma_20' in result
        assert 'ema_20' in result
        assert 'bollinger' in result
        assert 'macd' in result
    
    def test_summary_with_volume(self):
        """Hacim ile özetin çalıştığını kontrol eder."""
        prices = pd.Series(np.random.uniform(90, 110, 50))
        volumes = pd.Series(np.random.uniform(1e6, 2e6, 50))
        result = self.indicators.get_market_summary(prices, volumes)
        
        assert 'volume_analysis' in result


if __name__ == "__main__":
    pytest.main([__file__, '-v'])
