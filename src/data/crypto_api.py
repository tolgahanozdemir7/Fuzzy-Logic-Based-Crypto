"""
Kripto Para API Entegrasyonu

Bu modül, kripto para fiyat ve hacim verilerini çekmek için
çeşitli API'leri kullanır.

Desteklenen API'ler:
    - CoinGecko (ücretsiz, rate limit var)
    - Binance (daha fazla veri, kayıt gerekebilir)

Kullanım:
    api = CryptoAPI()
    data = api.get_price_data('bitcoin', days=30)
    print(data['prices'])
"""

import os
import requests
import pandas as pd
from datetime import datetime, timedelta
from typing import Optional, Dict, List, Union
import time

# Try to import logger, fallback to print if not available
try:
    from src.utils.logger import get_logger
    logger = get_logger(__name__)
except ImportError:
    import logging
    logger = logging.getLogger(__name__)


class CryptoAPI:
    """
    Kripto para verisi çekmek için API sarmalayıcı sınıf.
    
    Bu sınıf, CoinGecko API'sini kullanarak kripto para
    fiyat, hacim ve piyasa verilerini çeker.
    
    Attributes:
        base_url: CoinGecko API temel URL'si
        session: requests oturumu (bağlantı havuzu için)
    """
    
    # CoinGecko API endpoints
    COINGECKO_BASE = "https://api.coingecko.com/api/v3"
    
    # Popüler coin ID'leri
    POPULAR_COINS = {
        'btc': 'bitcoin',
        'bitcoin': 'bitcoin',
        'eth': 'ethereum',
        'ethereum': 'ethereum',
        'bnb': 'binancecoin',
        'xrp': 'ripple',
        'ada': 'cardano',
        'sol': 'solana',
        'doge': 'dogecoin',
        'dot': 'polkadot',
        'matic': 'matic-network',
        'avax': 'avalanche-2',
        'link': 'chainlink',
        'atom': 'cosmos',
        'ltc': 'litecoin'
    }
    
    def __init__(self, timeout: Optional[int] = None):
        """
        API istemcisini başlatır.
        
        Args:
            timeout: İstek zaman aşımı (saniye), None ise env'den alınır
        """
        self.session = requests.Session()
        self.session.headers.update({
            'Accept': 'application/json',
            'User-Agent': 'FuzzyTradingSystem/1.0'
        })
        
        # Environment variables with defaults
        self.timeout = timeout or int(os.environ.get('API_TIMEOUT', '30'))
        self._rate_limit_delay = float(os.environ.get('API_RATE_LIMIT_DELAY', '1.5'))
        self._max_retries = int(os.environ.get('API_MAX_RETRIES', '3'))
        self._last_request_time = 0
        
        logger.debug(f"CryptoAPI initialized: timeout={self.timeout}s, rate_limit={self._rate_limit_delay}s, max_retries={self._max_retries}")
    
    def _rate_limit(self) -> None:
        """Rate limiting uygular."""
        elapsed = time.time() - self._last_request_time
        if elapsed < self._rate_limit_delay:
            sleep_time = self._rate_limit_delay - elapsed
            logger.debug(f"Rate limiting: sleeping {sleep_time:.2f}s")
            time.sleep(sleep_time)
        self._last_request_time = time.time()
    
    def _get_coin_id(self, symbol: str) -> str:
        """Sembol veya isimden CoinGecko ID'sini döndürür."""
        symbol_lower = symbol.lower()
        return self.POPULAR_COINS.get(symbol_lower, symbol_lower)
    
    def _make_request(self, endpoint: str, params: Optional[dict] = None) -> dict:
        """
        API isteği yapar (exponential backoff ile retry destekli).
        
        Args:
            endpoint: API endpoint'i
            params: Query parametreleri
        
        Returns:
            JSON yanıtı
        
        Raises:
            Exception: Tüm retry'lar başarısız olduğunda
        """
        url = f"{self.COINGECKO_BASE}{endpoint}"
        last_exception = None
        
        for attempt in range(self._max_retries):
            self._rate_limit()
            
            try:
                logger.debug(f"API request: {endpoint} (attempt {attempt + 1}/{self._max_retries})")
                response = self.session.get(url, params=params, timeout=self.timeout)
                response.raise_for_status()
                
                logger.debug(f"API request successful: {endpoint}")
                return response.json()
                
            except requests.exceptions.HTTPError as e:
                if response.status_code == 429:
                    # Rate limit - exponential backoff
                    wait_time = (2 ** attempt) * self._rate_limit_delay
                    logger.warning(f"Rate limit hit, waiting {wait_time:.1f}s before retry")
                    time.sleep(wait_time)
                    last_exception = Exception(f"Rate limit aşıldı (attempt {attempt + 1})")
                else:
                    logger.error(f"HTTP error {response.status_code}: {e}")
                    raise Exception(f"HTTP hatası: {response.status_code}")
                    
            except requests.exceptions.Timeout:
                wait_time = (2 ** attempt)
                logger.warning(f"Request timeout, retrying in {wait_time}s")
                time.sleep(wait_time)
                last_exception = Exception("Zaman aşımı")
                
            except requests.exceptions.ConnectionError:
                wait_time = (2 ** attempt)
                logger.warning(f"Connection error, retrying in {wait_time}s")
                time.sleep(wait_time)
                last_exception = Exception("Bağlantı hatası")
                
            except requests.exceptions.RequestException as e:
                logger.error(f"Request failed: {e}")
                last_exception = Exception(f"API isteği başarısız: {str(e)}")
                break  # Don't retry on unknown errors
        
        # All retries failed
        logger.error(f"All {self._max_retries} retries failed for {endpoint}")
        raise last_exception or Exception("Bilinmeyen hata")

    
    def get_current_price(self, coin: str, currency: str = 'usd') -> Dict:
        """
        Anlık fiyat bilgisi alır.
        
        Args:
            coin: Kripto para sembolü veya ID'si (örn: 'btc', 'bitcoin')
            currency: Para birimi (varsayılan: 'usd')
        
        Returns:
            dict: Fiyat bilgileri
                - price: Anlık fiyat
                - change_24h: 24 saatlik değişim yüzdesi
                - volume_24h: 24 saatlik hacim
                - market_cap: Piyasa değeri
                - last_updated: Son güncelleme zamanı
        """
        coin_id = self._get_coin_id(coin)
        
        endpoint = "/simple/price"
        params = {
            'ids': coin_id,
            'vs_currencies': currency,
            'include_24hr_change': 'true',
            'include_24hr_vol': 'true',
            'include_market_cap': 'true',
            'include_last_updated_at': 'true'
        }
        
        data = self._make_request(endpoint, params)
        
        if coin_id not in data:
            raise ValueError(f"Coin bulunamadı: {coin}")
        
        coin_data = data[coin_id]
        
        return {
            'coin': coin_id,
            'currency': currency,
            'price': coin_data.get(currency, 0),
            'change_24h': coin_data.get(f'{currency}_24h_change', 0),
            'volume_24h': coin_data.get(f'{currency}_24h_vol', 0),
            'market_cap': coin_data.get(f'{currency}_market_cap', 0),
            'last_updated': datetime.fromtimestamp(
                coin_data.get('last_updated_at', 0)
            ).isoformat() if coin_data.get('last_updated_at') else None
        }
    
    def get_price_history(self, coin: str, days: int = 30, 
                          currency: str = 'usd') -> pd.DataFrame:
        """
        Geçmiş fiyat verilerini alır.
        
        Args:
            coin: Kripto para sembolü veya ID'si
            days: Kaç günlük veri (max 365)
            currency: Para birimi
        
        Returns:
            DataFrame: Tarihli fiyat verileri
                - timestamp: Zaman damgası
                - price: Fiyat
                - volume: Hacim
                - market_cap: Piyasa değeri
        """
        coin_id = self._get_coin_id(coin)
        
        endpoint = f"/coins/{coin_id}/market_chart"
        params = {
            'vs_currency': currency,
            'days': min(days, 365),
            'interval': 'daily' if days > 90 else None
        }
        
        # None değerleri temizle
        params = {k: v for k, v in params.items() if v is not None}
        
        data = self._make_request(endpoint, params)
        
        # DataFrame'e dönüştür
        df_prices = pd.DataFrame(data['prices'], columns=['timestamp', 'price'])
        df_volumes = pd.DataFrame(data['total_volumes'], columns=['timestamp', 'volume'])
        df_mcap = pd.DataFrame(data['market_caps'], columns=['timestamp', 'market_cap'])
        
        # Birleştir
        df = df_prices.merge(df_volumes, on='timestamp', how='left')
        df = df.merge(df_mcap, on='timestamp', how='left')
        
        # Timestamp'i datetime'a çevir
        df['timestamp'] = pd.to_datetime(df['timestamp'], unit='ms')
        df.set_index('timestamp', inplace=True)
        
        return df
    
    def get_ohlc(self, coin: str, days: int = 14, 
                 currency: str = 'usd') -> pd.DataFrame:
        """
        OHLC (Open-High-Low-Close) verisi alır.
        
        Args:
            coin: Kripto para sembolü veya ID'si
            days: Kaç günlük veri (1, 7, 14, 30, 90, 180, 365, max)
            currency: Para birimi
        
        Returns:
            DataFrame: OHLC verileri
        """
        coin_id = self._get_coin_id(coin)
        
        # CoinGecko sadece belirli gün değerlerini destekler
        valid_days = [1, 7, 14, 30, 90, 180, 365]
        actual_days = min([d for d in valid_days if d >= days], default=365)
        
        endpoint = f"/coins/{coin_id}/ohlc"
        params = {
            'vs_currency': currency,
            'days': actual_days
        }
        
        data = self._make_request(endpoint, params)
        
        df = pd.DataFrame(data, columns=['timestamp', 'open', 'high', 'low', 'close'])
        df['timestamp'] = pd.to_datetime(df['timestamp'], unit='ms')
        df.set_index('timestamp', inplace=True)
        
        return df
    
    def get_market_data(self, coin: str) -> Dict:
        """
        Detaylı piyasa verisi alır.
        
        Args:
            coin: Kripto para sembolü veya ID'si
        
        Returns:
            dict: Kapsamlı piyasa verileri
        """
        coin_id = self._get_coin_id(coin)
        
        endpoint = f"/coins/{coin_id}"
        params = {
            'localization': 'false',
            'tickers': 'false',
            'market_data': 'true',
            'community_data': 'false',
            'developer_data': 'false'
        }
        
        data = self._make_request(endpoint, params)
        market = data.get('market_data', {})
        
        return {
            'id': data.get('id'),
            'name': data.get('name'),
            'symbol': data.get('symbol'),
            'current_price': market.get('current_price', {}).get('usd'),
            'market_cap': market.get('market_cap', {}).get('usd'),
            'market_cap_rank': market.get('market_cap_rank'),
            'total_volume': market.get('total_volume', {}).get('usd'),
            'high_24h': market.get('high_24h', {}).get('usd'),
            'low_24h': market.get('low_24h', {}).get('usd'),
            'price_change_24h': market.get('price_change_24h'),
            'price_change_percentage_24h': market.get('price_change_percentage_24h'),
            'price_change_percentage_7d': market.get('price_change_percentage_7d'),
            'price_change_percentage_30d': market.get('price_change_percentage_30d'),
            'ath': market.get('ath', {}).get('usd'),
            'ath_change_percentage': market.get('ath_change_percentage', {}).get('usd'),
            'atl': market.get('atl', {}).get('usd'),
            'circulating_supply': market.get('circulating_supply'),
            'total_supply': market.get('total_supply'),
            'max_supply': market.get('max_supply'),
            'last_updated': data.get('last_updated')
        }
    
    def get_trending_coins(self) -> List[Dict]:
        """
        Trend olan coinleri getirir.
        
        Returns:
            list: Trend coin listesi
        """
        endpoint = "/search/trending"
        data = self._make_request(endpoint)
        
        coins = []
        for item in data.get('coins', []):
            coin = item.get('item', {})
            coins.append({
                'id': coin.get('id'),
                'name': coin.get('name'),
                'symbol': coin.get('symbol'),
                'market_cap_rank': coin.get('market_cap_rank'),
                'score': coin.get('score')
            })
        
        return coins
    
    def get_global_market_data(self) -> Dict:
        """
        Global piyasa verilerini getirir.
        
        Returns:
            dict: Global piyasa istatistikleri
        """
        endpoint = "/global"
        data = self._make_request(endpoint)
        
        global_data = data.get('data', {})
        
        return {
            'active_cryptocurrencies': global_data.get('active_cryptocurrencies'),
            'markets': global_data.get('markets'),
            'total_market_cap_usd': global_data.get('total_market_cap', {}).get('usd'),
            'total_volume_usd': global_data.get('total_volume', {}).get('usd'),
            'market_cap_percentage': global_data.get('market_cap_percentage', {}),
            'market_cap_change_percentage_24h': global_data.get('market_cap_change_percentage_24h_usd'),
            'updated_at': global_data.get('updated_at')
        }
    
    def calculate_volume_spike(self, coin: str, lookback_days: int = 30) -> Dict:
        """
        Hacim sıçramasını hesaplar.
        
        Mevcut hacmi son N günün ortalama hacmiyle karşılaştırır.
        Panik göstergesi olarak kullanılır.
        
        Args:
            coin: Kripto para
            lookback_days: Geriye bakış periyodu
        
        Returns:
            dict: Hacim analizi
                - current_volume: Mevcut hacim
                - average_volume: Ortalama hacim
                - volume_ratio: Hacim oranı (1.0 = normal)
                - spike_percentage: Sıçrama yüzdesi
                - is_spike: Sıçrama var mı (> %50)
        """
        # Geçmiş verileri al
        df = self.get_price_history(coin, days=lookback_days)
        
        if df.empty:
            return {
                'current_volume': 0,
                'average_volume': 0,
                'volume_ratio': 1.0,
                'spike_percentage': 0,
                'is_spike': False
            }
        
        current_volume = df['volume'].iloc[-1]
        average_volume = df['volume'].mean()
        
        if average_volume > 0:
            volume_ratio = current_volume / average_volume
            spike_percentage = (volume_ratio - 1) * 100
        else:
            volume_ratio = 1.0
            spike_percentage = 0
        
        return {
            'current_volume': current_volume,
            'average_volume': average_volume,
            'volume_ratio': round(volume_ratio, 2),
            'spike_percentage': round(spike_percentage, 1),
            'is_spike': spike_percentage > 50  # %50'den fazla artış = spike
        }
    
    def get_fear_greed_index(self) -> Dict:
        """
        Kripto Fear & Greed Index (Korku/Açgözlülük Endeksi) alır.
        
        Alternative.me API kullanır.
        0 = Aşırı Korku, 100 = Aşırı Açgözlülük
        
        Returns:
            dict: Fear & Greed Index verileri
                - value: Endeks değeri (0-100)
                - value_classification: Sınıflandırma (Fear, Greed, vb.)
                - timestamp: Güncelleme zamanı
                - time_until_update: Sonraki güncellemeye kalan süre
        """
        try:
            url = "https://api.alternative.me/fng/"
            params = {'limit': 1}
            
            response = self.session.get(url, params=params, timeout=10)
            response.raise_for_status()
            data = response.json()
            
            if 'data' in data and len(data['data']) > 0:
                fng = data['data'][0]
                return {
                    'value': int(fng.get('value', 50)),
                    'value_classification': fng.get('value_classification', 'Neutral'),
                    'timestamp': fng.get('timestamp'),
                    'time_until_update': fng.get('time_until_update'),
                    'success': True
                }
            else:
                return {
                    'value': 50,
                    'value_classification': 'Neutral',
                    'success': False,
                    'error': 'Veri bulunamadı'
                }
        except Exception as e:
            return {
                'value': 50,
                'value_classification': 'Neutral',
                'success': False,
                'error': str(e)
            }
    
    def get_fear_greed_history(self, days: int = 30) -> pd.DataFrame:
        """
        Fear & Greed Index geçmiş verilerini alır.
        
        Args:
            days: Kaç günlük veri
        
        Returns:
            DataFrame: Tarihli Fear & Greed verileri
        """
        try:
            url = "https://api.alternative.me/fng/"
            params = {'limit': days}
            
            response = self.session.get(url, params=params, timeout=10)
            response.raise_for_status()
            data = response.json()
            
            if 'data' in data:
                df = pd.DataFrame(data['data'])
                df['value'] = df['value'].astype(int)
                df['timestamp'] = pd.to_datetime(df['timestamp'].astype(int), unit='s')
                df.set_index('timestamp', inplace=True)
                return df
            else:
                return pd.DataFrame()
        except Exception:
            return pd.DataFrame()


class MockCryptoAPI(CryptoAPI):
    """
    Test ve offline kullanım için sahte API.
    Gerçek API çağrısı yapmadan örnek veri döndürür.
    """
    
    def __init__(self):
        """Mock API'yi başlatır."""
        pass
    
    def get_current_price(self, coin: str, currency: str = 'usd') -> Dict:
        """Sahte anlık fiyat."""
        import random
        
        prices = {
            'bitcoin': 45000 + random.uniform(-2000, 2000),
            'ethereum': 2500 + random.uniform(-200, 200),
            'solana': 100 + random.uniform(-10, 10)
        }
        
        coin_id = self._get_coin_id(coin)
        price = prices.get(coin_id, 100 + random.uniform(-10, 10))
        
        return {
            'coin': coin_id,
            'currency': currency,
            'price': round(price, 2),
            'change_24h': round(random.uniform(-5, 5), 2),
            'volume_24h': random.uniform(1e9, 5e9),
            'market_cap': price * random.uniform(1e7, 1e8),
            'last_updated': datetime.now().isoformat()
        }
    
    def get_price_history(self, coin: str, days: int = 30,
                          currency: str = 'usd') -> pd.DataFrame:
        """Sahte geçmiş verisi."""
        import numpy as np
        
        coin_id = self._get_coin_id(coin)
        base_price = {'bitcoin': 45000, 'ethereum': 2500}.get(coin_id, 100)
        
        dates = pd.date_range(end=datetime.now(), periods=days, freq='D')
        
        # Random walk ile fiyat simülasyonu
        returns = np.random.normal(0, 0.02, days)
        prices = base_price * np.cumprod(1 + returns)
        
        volumes = np.random.uniform(1e9, 5e9, days)
        market_caps = prices * np.random.uniform(1e7, 1e8, days)
        
        df = pd.DataFrame({
            'price': prices,
            'volume': volumes,
            'market_cap': market_caps
        }, index=dates)
        
        return df


if __name__ == "__main__":
    # Test
    print("CryptoAPI Test")
    print("=" * 50)
    
    # Mock API ile test (gerçek API çağrısı yapmaz)
    api = MockCryptoAPI()
    
    print("\n1. Anlık Fiyat (Mock):")
    price = api.get_current_price('bitcoin')
    print(f"   Bitcoin: ${price['price']:,.2f}")
    print(f"   24h Değişim: {price['change_24h']:+.2f}%")
    
    print("\n2. Fiyat Geçmişi (Mock):")
    history = api.get_price_history('bitcoin', days=7)
    print(history.tail())
    
    print("\n3. Hacim Sıçraması (Mock):")
    spike = api.calculate_volume_spike('bitcoin', lookback_days=30)
    print(f"   Hacim Oranı: {spike['volume_ratio']}x")
    print(f"   Sıçrama: {spike['spike_percentage']:+.1f}%")
    print(f"   Spike Var mı: {spike['is_spike']}")
    
    # Gerçek API testi (opsiyonel)
    print("\n" + "=" * 50)
    print("Gerçek API testi için CryptoAPI() kullanın.")
