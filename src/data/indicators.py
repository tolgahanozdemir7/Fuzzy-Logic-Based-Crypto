"""
Teknik Analiz Göstergeleri

Bu modül, kripto al/sat kararları için kullanılan
teknik analiz göstergelerini hesaplar.

Göstergeler:
    - RSI (Relative Strength Index): 0-100 arası momentum göstergesi
    - Volatilite: Fiyat değişkenliği ölçüsü
    - Hacim Sıçraması: Anormal hacim tespit göstergesi

Kullanım:
    indicators = TechnicalIndicators()
    rsi = indicators.calculate_rsi(prices, period=14)
    volatility = indicators.calculate_volatility(prices)
"""

import numpy as np
import pandas as pd
from typing import Union, List, Optional


class TechnicalIndicators:
    """
    Teknik analiz göstergelerini hesaplayan sınıf.
    
    Bu sınıf, kripto para fiyat verilerinden çeşitli
    teknik göstergeleri hesaplar.
    
    Attributes:
        DEFAULT_RSI_PERIOD: Varsayılan RSI periyodu (14)
        DEFAULT_VOLATILITY_PERIOD: Varsayılan volatilite periyodu (20)
    """
    
    DEFAULT_RSI_PERIOD = 14
    DEFAULT_VOLATILITY_PERIOD = 20
    DEFAULT_MA_PERIOD = 20
    
    def __init__(self):
        """Teknik gösterge hesaplayıcıyı başlatır."""
        pass
    
    def calculate_rsi(self, prices: Union[pd.Series, List, np.ndarray],
                      period: int = None) -> float:
        """
        RSI (Relative Strength Index) hesaplar.
        
        RSI, bir varlığın aşırı alım veya aşırı satım durumunu
        ölçen bir momentum göstergesidir.
        
        Formül:
            RSI = 100 - (100 / (1 + RS))
            RS = Ortalama Kazanç / Ortalama Kayıp
        
        Args:
            prices: Fiyat serisi (kapanış fiyatları)
            period: RSI periyodu (varsayılan: 14)
        
        Returns:
            float: RSI değeri (0-100)
        
        Yorumlama:
            - RSI > 70: Aşırı alım (overbought) - Satış sinyali
            - RSI < 30: Aşırı satım (oversold) - Alış sinyali
            - RSI ≈ 50: Nötr
        """
        if period is None:
            period = self.DEFAULT_RSI_PERIOD
        
        # Pandas Series'e dönüştür
        if isinstance(prices, list):
            prices = pd.Series(prices)
        elif isinstance(prices, np.ndarray):
            prices = pd.Series(prices)
        
        if len(prices) < period + 1:
            # Yeterli veri yoksa orta değer döndür
            return 50.0
        
        # Fiyat değişimleri
        delta = prices.diff()
        
        # Kazançlar ve kayıplar
        gain = delta.where(delta > 0, 0)
        loss = (-delta).where(delta < 0, 0)
        
        # Üstel hareketli ortalama (EMA)
        avg_gain = gain.ewm(span=period, min_periods=period).mean()
        avg_loss = loss.ewm(span=period, min_periods=period).mean()
        
        # Son değerleri al
        last_avg_gain = avg_gain.iloc[-1]
        last_avg_loss = avg_loss.iloc[-1]
        
        # RS hesapla
        if last_avg_loss == 0:
            if last_avg_gain == 0:
                return 50.0  # Değişim yok
            return 100.0  # Sadece kazanç
        
        rs = last_avg_gain / last_avg_loss
        rsi = 100 - (100 / (1 + rs))
        
        return round(rsi, 2)
    
    def calculate_rsi_series(self, prices: pd.Series,
                             period: int = None) -> pd.Series:
        """
        RSI serisini hesaplar (her zaman noktası için).
        
        Args:
            prices: Fiyat serisi
            period: RSI periyodu
        
        Returns:
            pd.Series: RSI değerleri serisi
        """
        if period is None:
            period = self.DEFAULT_RSI_PERIOD
        
        delta = prices.diff()
        gain = delta.where(delta > 0, 0)
        loss = (-delta).where(delta < 0, 0)
        
        avg_gain = gain.ewm(span=period, min_periods=period).mean()
        avg_loss = loss.ewm(span=period, min_periods=period).mean()
        
        rs = avg_gain / avg_loss
        rsi = 100 - (100 / (1 + rs))
        
        return rsi.round(2)
    
    def calculate_volatility(self, prices: Union[pd.Series, List, np.ndarray],
                             period: int = None,
                             method: str = 'std') -> float:
        """
        Volatilite (fiyat değişkenliği) hesaplar.
        
        Volatilite, fiyatların ne kadar dalgalı olduğunu ölçer.
        Yüksek volatilite = yüksek risk, yüksek potansiyel getiri.
        
        Args:
            prices: Fiyat serisi
            period: Hesaplama periyodu (varsayılan: 20)
            method: Hesaplama yöntemi
                - 'std': Standart sapma (varsayılan)
                - 'atr': Average True Range
                - 'parkinson': Parkinson volatilitesi
        
        Returns:
            float: Volatilite değeri (0-100 arası normalize)
        
        Yorumlama:
            - < 20: Düşük volatilite (sakin piyasa)
            - 20-50: Orta volatilite
            - > 50: Yüksek volatilite (dalgalı piyasa)
        """
        if period is None:
            period = self.DEFAULT_VOLATILITY_PERIOD
        
        # Pandas Series'e dönüştür
        if isinstance(prices, list):
            prices = pd.Series(prices)
        elif isinstance(prices, np.ndarray):
            prices = pd.Series(prices)
        
        if len(prices) < period:
            return 25.0  # Varsayılan orta değer
        
        if method == 'std':
            # Yüzdelik değişimlerin standart sapması
            returns = prices.pct_change().dropna()
            if len(returns) < 2:
                return 25.0
            
            volatility = returns.tail(period).std() * 100
            
            # 0-100 arasına normalize et (maksimum %10 günlük volatilite varsayımı)
            normalized = min(volatility * 10, 100)
            
        elif method == 'atr':
            # Basitleştirilmiş ATR (sadece close fiyatı ile)
            high_low = prices.rolling(2).apply(lambda x: x.max() - x.min())
            atr = high_low.rolling(period).mean().iloc[-1]
            
            # Ortalama fiyata göre yüzde
            avg_price = prices.tail(period).mean()
            normalized = min((atr / avg_price) * 100 * 10, 100)
            
        else:
            raise ValueError(f"Bilinmeyen volatilite yöntemi: {method}")
        
        return round(normalized, 2)
    
    def calculate_volume_spike(self, volumes: Union[pd.Series, List, np.ndarray],
                               lookback_period: int = 20) -> dict:
        """
        Hacim sıçramasını hesaplar.
        
        Mevcut hacim, geçmiş ortalama hacimle karşılaştırılır.
        Ani hacim artışları panik göstergesi olabilir.
        
        Args:
            volumes: Hacim serisi
            lookback_period: Geriye bakış periyodu
        
        Returns:
            dict: Hacim analizi
                - current_volume: Mevcut hacim
                - average_volume: Ortalama hacim
                - ratio: Hacim oranı
                - panic_level: Panik seviyesi (0-100)
        """
        if isinstance(volumes, list):
            volumes = pd.Series(volumes)
        elif isinstance(volumes, np.ndarray):
            volumes = pd.Series(volumes)
        
        if len(volumes) < lookback_period:
            return {
                'current_volume': volumes.iloc[-1] if len(volumes) > 0 else 0,
                'average_volume': volumes.mean() if len(volumes) > 0 else 0,
                'ratio': 1.0,
                'panic_level': 25.0
            }
        
        current = volumes.iloc[-1]
        average = volumes.iloc[-lookback_period:-1].mean()
        
        if average > 0:
            ratio = current / average
        else:
            ratio = 1.0
        
        # Panik seviyesini hesapla
        # Ratio 1.0 = %0 panik, 2.0 = %50 panik, 3.0+ = %100 panik
        panic_level = min(max((ratio - 1) * 50, 0), 100)
        
        return {
            'current_volume': current,
            'average_volume': average,
            'ratio': round(ratio, 2),
            'panic_level': round(panic_level, 2)
        }
    
    def calculate_comprehensive_panic(self, prices: pd.Series, volumes: pd.Series = None,
                                     rsi: float = None, volatility: float = None,
                                     fear_greed_index: int = None) -> dict:
        """
        Kapsamlı panik seviyesi hesaplar.
        
        Birden fazla faktörü birleştirerek gerçekçi bir panik seviyesi üretir:
        - Hacim sıçraması (varsa)
        - Fiyat düşüşü (son 24 saat, 7 gün)
        - Volatilite (yüksek volatilite = panik)
        - RSI (aşırı satım = panik)
        - Korku Endeksi (düşük = panik)
        
        Args:
            prices: Fiyat serisi
            volumes: Hacim serisi (opsiyonel)
            rsi: RSI değeri (opsiyonel, hesaplanır)
            volatility: Volatilite değeri (opsiyonel, hesaplanır)
            fear_greed_index: Korku/Açgözlülük endeksi 0-100 (opsiyonel)
        
        Returns:
            dict: Panik analizi
                - panic_level: Genel panik seviyesi (0-100)
                - volume_panic: Hacim bazlı panik
                - price_panic: Fiyat düşüşü bazlı panik
                - volatility_panic: Volatilite bazlı panik
                - rsi_panic: RSI bazlı panik
                - fear_panic: Korku endeksi bazlı panik
                - breakdown: Her faktörün ağırlığı
        """
        panic_components = {}
        weights = {}
        
        # 1. Hacim Panik (Ağırlık: 20%)
        if volumes is not None and len(volumes) > 20:
            vol_analysis = self.calculate_volume_spike(volumes, lookback_period=20)
            volume_panic = vol_analysis['panic_level']
            panic_components['volume'] = volume_panic
            weights['volume'] = 0.20
        else:
            panic_components['volume'] = 0
            weights['volume'] = 0
        
        # 2. Fiyat Düşüşü Panik (Ağırlık: 25%)
        if len(prices) >= 7:
            # Son 24 saat düşüş
            price_change_24h = ((prices.iloc[-1] / prices.iloc[-2]) - 1) * 100 if len(prices) > 1 else 0
            # Son 7 gün düşüş
            price_change_7d = ((prices.iloc[-1] / prices.iloc[-7]) - 1) * 100 if len(prices) > 7 else 0
            
            # Düşüş ne kadar büyükse panik o kadar yüksek
            # -5% = 25 panik, -10% = 50 panik, -20% = 100 panik
            panic_24h = min(max(abs(min(price_change_24h, 0)) * 5, 0), 100)
            panic_7d = min(max(abs(min(price_change_7d, 0)) * 2.5, 0), 100)
            
            price_panic = (panic_24h * 0.6 + panic_7d * 0.4)  # 24h daha önemli
            panic_components['price'] = price_panic
            weights['price'] = 0.25
        else:
            panic_components['price'] = 0
            weights['price'] = 0
        
        # 3. Volatilite Panik (Ağırlık: 20%)
        if volatility is None:
            volatility = self.calculate_volatility(prices, period=20)
        
        # Yüksek volatilite = panik
        # 0-30% = düşük panik, 30-60% = orta panik, 60%+ = yüksek panik
        volatility_panic = min(max((volatility - 20) * 2, 0), 100)
        panic_components['volatility'] = volatility_panic
        weights['volatility'] = 0.20
        
        # 4. RSI Panik (Ağırlık: 15%)
        if rsi is None:
            rsi = self.calculate_rsi(prices, period=14)
        
        # Aşırı satım = panik
        # RSI < 30 = yüksek panik, RSI 30-50 = orta panik, RSI > 50 = düşük panik
        if rsi < 30:
            rsi_panic = 100 - (rsi * 3.33)  # RSI 0 = 100 panik, RSI 30 = 0 panik
        elif rsi < 50:
            rsi_panic = (50 - rsi) * 2  # RSI 30 = 40 panik, RSI 50 = 0 panik
        else:
            rsi_panic = 0
        
        panic_components['rsi'] = rsi_panic
        weights['rsi'] = 0.15
        
        # 5. Korku Endeksi Panik (Ağırlık: 20%)
        if fear_greed_index is not None:
            # Düşük korku endeksi = yüksek panik
            # 0 = 100 panik, 25 = 50 panik, 50 = 0 panik
            fear_panic = max(100 - (fear_greed_index * 2), 0)
            panic_components['fear'] = fear_panic
            weights['fear'] = 0.20
        else:
            panic_components['fear'] = 0
            weights['fear'] = 0
        
        # Ağırlıklı ortalama hesapla
        total_weight = sum(weights.values())
        if total_weight > 0:
            weighted_panic = sum(panic_components[k] * weights[k] for k in panic_components) / total_weight
        else:
            weighted_panic = 25.0  # Varsayılan
        
        return {
            'panic_level': round(weighted_panic, 2),
            'volume_panic': round(panic_components.get('volume', 0), 2),
            'price_panic': round(panic_components.get('price', 0), 2),
            'volatility_panic': round(panic_components.get('volatility', 0), 2),
            'rsi_panic': round(panic_components.get('rsi', 0), 2),
            'fear_panic': round(panic_components.get('fear', 0), 2),
            'breakdown': {k: f"{v*100:.1f}%" for k, v in weights.items() if v > 0}
        }

    
    def calculate_sma(self, prices: pd.Series, period: int = None) -> float:
        """
        Basit Hareketli Ortalama (SMA) hesaplar.
        
        Args:
            prices: Fiyat serisi
            period: Periyot
        
        Returns:
            float: SMA değeri
        """
        if period is None:
            period = self.DEFAULT_MA_PERIOD
        
        if len(prices) < period:
            return prices.mean()
        
        return round(prices.tail(period).mean(), 2)
    
    def calculate_ema(self, prices: pd.Series, period: int = None) -> float:
        """
        Üstel Hareketli Ortalama (EMA) hesaplar.
        
        Args:
            prices: Fiyat serisi
            period: Periyot
        
        Returns:
            float: EMA değeri
        """
        if period is None:
            period = self.DEFAULT_MA_PERIOD
        
        if len(prices) < period:
            return prices.mean()
        
        ema = prices.ewm(span=period, adjust=False).mean()
        return round(ema.iloc[-1], 2)
    
    def calculate_bollinger_bands(self, prices: pd.Series,
                                   period: int = 20,
                                   std_dev: float = 2.0) -> dict:
        """
        Bollinger Bantları hesaplar.
        
        Args:
            prices: Fiyat serisi
            period: Periyot
            std_dev: Standart sapma çarpanı
        
        Returns:
            dict: Bollinger bant değerleri
        """
        if len(prices) < period:
            middle = prices.mean()
            return {
                'upper': middle * 1.02,
                'middle': middle,
                'lower': middle * 0.98,
                'bandwidth': 4.0,
                'position': 50.0  # Yüzde pozisyon
            }
        
        middle = prices.rolling(period).mean().iloc[-1]
        std = prices.rolling(period).std().iloc[-1]
        
        upper = middle + (std_dev * std)
        lower = middle - (std_dev * std)
        
        current_price = prices.iloc[-1]
        bandwidth = ((upper - lower) / middle) * 100
        
        # Fiyatın bant içindeki pozisyonu (0 = alt bant, 100 = üst bant)
        if upper != lower:
            position = ((current_price - lower) / (upper - lower)) * 100
        else:
            position = 50.0
        
        return {
            'upper': round(upper, 2),
            'middle': round(middle, 2),
            'lower': round(lower, 2),
            'bandwidth': round(bandwidth, 2),
            'position': round(min(max(position, 0), 100), 2)
        }
    
    def calculate_macd(self, prices: pd.Series,
                        fast_period: int = 12,
                        slow_period: int = 26,
                        signal_period: int = 9) -> dict:
        """
        MACD (Moving Average Convergence Divergence) hesaplar.
        
        Args:
            prices: Fiyat serisi
            fast_period: Hızlı EMA periyodu
            slow_period: Yavaş EMA periyodu
            signal_period: Sinyal hattı periyodu
        
        Returns:
            dict: MACD değerleri
        """
        if len(prices) < slow_period:
            return {
                'macd': 0,
                'signal': 0,
                'histogram': 0,
                'trend': 'neutral'
            }
        
        fast_ema = prices.ewm(span=fast_period, adjust=False).mean()
        slow_ema = prices.ewm(span=slow_period, adjust=False).mean()
        
        macd_line = fast_ema - slow_ema
        signal_line = macd_line.ewm(span=signal_period, adjust=False).mean()
        histogram = macd_line - signal_line
        
        # Trend belirleme
        if histogram.iloc[-1] > 0 and histogram.iloc[-1] > histogram.iloc[-2]:
            trend = 'bullish'
        elif histogram.iloc[-1] < 0 and histogram.iloc[-1] < histogram.iloc[-2]:
            trend = 'bearish'
        else:
            trend = 'neutral'
        
        return {
            'macd': round(macd_line.iloc[-1], 4),
            'signal': round(signal_line.iloc[-1], 4),
            'histogram': round(histogram.iloc[-1], 4),
            'trend': trend
        }
    
    def calculate_trend(self, prices: Union[pd.Series, List, np.ndarray],
                        short_period: int = 10,
                        long_period: int = 30) -> float:
        """
        Trend gücünü ve yönünü hesaplar.
        
        EMA crossover ve MACD kombinasyonu ile trend skoru üretir.
        
        Args:
            prices: Fiyat serisi
            short_period: Kısa periyot EMA (varsayılan: 10)
            long_period: Uzun periyot EMA (varsayılan: 30)
        
        Returns:
            float: Trend skoru (-100 ile +100 arası)
                - Negatif değerler = Düşüş trendi
                - Pozitif değerler = Yükseliş trendi
                - Mutlak değer = Trend gücü
        
        Yorumlama:
            - < -50: Güçlü düşüş
            - -50 ile -20: Orta düşüş
            - -20 ile +20: Yatay
            - +20 ile +50: Orta yükseliş
            - > +50: Güçlü yükseliş
        """
        if isinstance(prices, list):
            prices = pd.Series(prices)
        elif isinstance(prices, np.ndarray):
            prices = pd.Series(prices)
        
        if len(prices) < long_period + 5:
            return 0.0  # Yeterli veri yok
        
        # EMA hesapla
        short_ema = prices.ewm(span=short_period, adjust=False).mean()
        long_ema = prices.ewm(span=long_period, adjust=False).mean()
        
        # EMA farkı (yüzde olarak)
        current_price = prices.iloc[-1]
        if current_price == 0:
            return 0.0
        
        ema_diff_pct = ((short_ema.iloc[-1] - long_ema.iloc[-1]) / current_price) * 100
        
        # Fiyat momentum (son N gün değişimi)
        momentum_period = min(10, len(prices) - 1)
        price_momentum = ((prices.iloc[-1] / prices.iloc[-momentum_period]) - 1) * 100
        
        # EMA eğimi (son 5 gün)
        short_ema_slope = ((short_ema.iloc[-1] / short_ema.iloc[-5]) - 1) * 100 if len(prices) >= 5 else 0
        
        # MACD histogramı
        fast_ema = prices.ewm(span=12, adjust=False).mean()
        slow_ema = prices.ewm(span=26, adjust=False).mean()
        macd_line = fast_ema - slow_ema
        signal_line = macd_line.ewm(span=9, adjust=False).mean()
        histogram = macd_line - signal_line
        
        # MACD histogramı yönü
        if len(histogram) >= 2:
            macd_direction = 1 if histogram.iloc[-1] > histogram.iloc[-2] else -1
        else:
            macd_direction = 0
        
        # Bileşik trend skoru hesapla
        # Ağırlıklar: EMA farkı %40, momentum %30, EMA eğimi %20, MACD %10
        trend_score = (
            ema_diff_pct * 8 * 0.4 +  # EMA farkını skala et
            price_momentum * 5 * 0.3 +  # Momentum
            short_ema_slope * 10 * 0.2 +  # EMA eğimi
            macd_direction * 20 * 0.1  # MACD yönü
        )
        
        # -100 ile +100 arasına normalize et
        trend_score = max(min(trend_score, 100), -100)
        
        return round(trend_score, 2)
    
    def get_all_fuzzy_inputs(self, prices: pd.Series, 
                              volumes: pd.Series = None) -> dict:
        """
        Bulanık mantık sistemi için tüm girdileri hesaplar.
        
        Args:
            prices: Fiyat serisi
            volumes: Hacim serisi (opsiyonel)
        
        Returns:
            dict: Bulanık mantık için gerekli tüm göstergeler
                - volatility: 0-100
                - rsi: 0-100
                - panic_level: 0-100 (volumes varsa)
                - trend: -100 ile +100
        """
        result = {
            'volatility': self.calculate_volatility(prices),
            'rsi': self.calculate_rsi(prices),
            'trend': self.calculate_trend(prices)
        }
        
        if volumes is not None and len(volumes) > 0:
            volume_analysis = self.calculate_volume_spike(volumes)
            result['panic_level'] = volume_analysis['panic_level']
        else:
            result['panic_level'] = 25.0  # Varsayılan orta değer
        
        return result
    
    def get_market_summary(self, prices: pd.Series, volumes: pd.Series = None) -> dict:
        """
        Kapsamlı piyasa özeti döndürür.
        
        Args:
            prices: Fiyat serisi
            volumes: Hacim serisi (opsiyonel)
        
        Returns:
            dict: Tüm göstergelerin özeti
        """
        summary = {
            'rsi': self.calculate_rsi(prices),
            'volatility': self.calculate_volatility(prices),
            'sma_20': self.calculate_sma(prices, 20),
            'ema_20': self.calculate_ema(prices, 20),
            'bollinger': self.calculate_bollinger_bands(prices),
            'macd': self.calculate_macd(prices),
            'current_price': prices.iloc[-1] if len(prices) > 0 else 0,
            'price_change_24h': ((prices.iloc[-1] / prices.iloc[-2]) - 1) * 100 
                               if len(prices) > 1 else 0
        }
        
        if volumes is not None:
            summary['volume_analysis'] = self.calculate_volume_spike(volumes)
        
        return summary


if __name__ == "__main__":
    # Test
    import numpy as np
    
    print("Teknik Göstergeler Testi")
    print("=" * 50)
    
    # Örnek veri oluştur
    np.random.seed(42)
    n = 100
    
    # Random walk fiyat simülasyonu
    returns = np.random.normal(0, 0.02, n)
    prices = 100 * np.cumprod(1 + returns)
    prices = pd.Series(prices)
    
    # Hacim verisi
    volumes = np.random.uniform(1e6, 1e7, n)
    # Son gün hacim sıçraması ekle
    volumes[-1] = volumes.mean() * 2.5
    volumes = pd.Series(volumes)
    
    # Göstergeleri hesapla
    indicators = TechnicalIndicators()
    
    print(f"\n1. RSI (14 periyot): {indicators.calculate_rsi(prices)}")
    print(f"   RSI < 30: Aşırı satım, RSI > 70: Aşırı alım")
    
    print(f"\n2. Volatilite: {indicators.calculate_volatility(prices)}%")
    print(f"   < 20: Düşük, 20-50: Orta, > 50: Yüksek")
    
    print(f"\n3. SMA-20: {indicators.calculate_sma(prices, 20)}")
    print(f"   EMA-20: {indicators.calculate_ema(prices, 20)}")
    
    print("\n4. Hacim Analizi:")
    volume_analysis = indicators.calculate_volume_spike(volumes)
    print(f"   Hacim Oranı: {volume_analysis['ratio']}x")
    print(f"   Panik Seviyesi: {volume_analysis['panic_level']}%")
    
    print("\n5. Bollinger Bantları:")
    bb = indicators.calculate_bollinger_bands(prices)
    print(f"   Üst: {bb['upper']}, Orta: {bb['middle']}, Alt: {bb['lower']}")
    print(f"   Fiyat Pozisyonu: %{bb['position']}")
    
    print("\n6. MACD:")
    macd = indicators.calculate_macd(prices)
    print(f"   MACD: {macd['macd']}, Signal: {macd['signal']}")
    print(f"   Trend: {macd['trend']}")
    
    print("\n" + "=" * 50)
    print("Piyasa Özeti:")
    summary = indicators.get_market_summary(prices, volumes)
    for key, value in summary.items():
        if isinstance(value, dict):
            print(f"  {key}:")
            for k, v in value.items():
                print(f"    {k}: {v}")
        else:
            print(f"  {key}: {value}")
