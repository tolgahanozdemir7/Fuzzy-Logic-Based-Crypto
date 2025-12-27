# 📚 API Referansı

> Tüm modüller için kapsamlı API dokümantasyonu

---

## 📋 İçindekiler

- [src.fuzzy - Bulanık Mantık Modülü](#srcfuzzy---bulanık-mantık-modülü)
- [src.data - Veri Modülü](#srcdata---veri-modülü)
- [src.user - Kullanıcı Modülü](#srcuser---kullanıcı-modülü)
- [Kullanım Örnekleri](#-kullanım-örnekleri)

---

## src.fuzzy - Bulanık Mantık Modülü

```mermaid
classDiagram
    class AdvancedFuzzyTradingEngine {
        <<Ana Motor>>
    }
    class AdvancedFuzzyVariables {
        <<Değişkenler>>
    }
    class AdvancedFuzzyRules {
        <<Kurallar>>
    }
    class FuzzyExplainer {
        <<XAI>>
    }
    
    AdvancedFuzzyVariables <-- AdvancedFuzzyRules
    AdvancedFuzzyRules <-- AdvancedFuzzyTradingEngine
    AdvancedFuzzyTradingEngine --> FuzzyExplainer
```

### AdvancedFuzzyTradingEngine

Ana bulanık mantık çıkarım motoru.

```python
from src.fuzzy import AdvancedFuzzyTradingEngine

engine = AdvancedFuzzyTradingEngine()
```

#### evaluate()

Tam değerlendirme yapar (7 giriş, 4 çıkış).

```python
def evaluate(
    self,
    volatility: float,      # 0-100
    rsi: float,             # 0-100
    sentiment: float,       # -1 to +1
    panic_level: float,     # 0-100
    trend: float = 0,       # -100 to +100
    user_risk_tolerance: float = 50,  # 0-100
    portfolio_exposure: float = 25    # 0-100
) -> dict
```

**Parametreler:**

| Parametre | Tip | Aralık | Varsayılan | Açıklama |
|-----------|-----|--------|------------|----------|
| `volatility` | float | 0-100 | Zorunlu | Piyasa volatilitesi |
| `rsi` | float | 0-100 | Zorunlu | RSI değeri |
| `sentiment` | float | -1 to +1 | Zorunlu | Duygu skoru |
| `panic_level` | float | 0-100 | Zorunlu | Panik seviyesi |
| `trend` | float | -100 to +100 | 0 | Trend değeri |
| `user_risk_tolerance` | float | 0-100 | 50 | Kullanıcı risk toleransı |
| `portfolio_exposure` | float | 0-100 | 25 | Portföy exposure |

**Dönen Değer:**

```python
{
    # Karar
    'decision': str,           # 'GÜÇLÜ AL', 'AL', 'GÖZLEMLE', 'SAT', 'GÜÇLÜ SAT'
    'decision_score': float,   # 0-100
    'decision_category': str,  # 'guclu_al', 'al', 'gozlemle', 'sat', 'guclu_sat'
    'decision_emoji': str,     # '💚', '🟢', '🟡', '🟠', '🔴'
    
    # Risk
    'risk': str,               # 'ÇOK DÜŞÜK', 'DÜŞÜK', 'ORTA', 'YÜKSEK', 'ÇOK YÜKSEK'
    'risk_score': float,       # 0-100
    'risk_category': str,
    'risk_emoji': str,
    
    # Pozisyon
    'position_size': str,      # 'POZİSYON YOK', 'ÇOK KÜÇÜK', 'KÜÇÜK', 'ORTA', 'BÜYÜK', 'MAKSİMUM'
    'position_size_score': float,
    'position_percentage': float,  # Max sermaye yüzdesi (0-10)
    
    # Güven
    'confidence': str,
    'confidence_score': float,
    
    # Ek bilgiler
    'inputs': dict,            # Giriş değerleri
    'membership_degrees': dict, # Üyelik dereceleri
    'active_rules': list,      # Aktif kurallar
    'overall_signal_strength': float,
    'risk_reward_ratio': float
}
```

**Örnek:**

```python
result = engine.evaluate(
    volatility=25,
    rsi=28,
    sentiment=0.4,
    panic_level=15,
    trend=45,
    user_risk_tolerance=50,
    portfolio_exposure=20
)

print(f"Karar: {result['decision']}")  # AL
print(f"Risk: {result['risk']}")       # DÜŞÜK
print(f"Pozisyon: {result['position_percentage']}%")  # 5.2
```

#### evaluate_simple()

Basit değerlendirme (4 giriş, varsayılan değerlerle).

```python
def evaluate_simple(
    self,
    volatility: float,
    rsi: float,
    sentiment: float,
    panic_level: float
) -> dict
```

#### get_recommendation_text()

İnsan-okunabilir öneri metni üretir.

```python
def get_recommendation_text(self, result: dict) -> str
```

**Örnek:**

```python
text = engine.get_recommendation_text(result)
print(text)
# 📊 KARAR: 🟢 AL
# ⚠️ RİSK: 😌 DÜŞÜK
# 📐 POZİSYON: 🔵 ORTA (Max %5.2)
# 💡 GÜVEN: 👍 YÜKSEK
```

---

### AdvancedFuzzyVariables

Bulanık değişkenleri ve üyelik fonksiyonlarını yönetir.

```python
from src.fuzzy import AdvancedFuzzyVariables

variables = AdvancedFuzzyVariables()
```

#### Giriş Değişkenleri (Antecedent)

| Özellik | Tip | Aralık | Dilsel Değerler |
|---------|-----|--------|-----------------|
| `volatility` | Antecedent | 0-100 | çok_düşük, düşük, orta, yüksek, çok_yüksek |
| `rsi` | Antecedent | 0-100 | aşırı_satım, düşük, normal, yüksek, aşırı_alım |
| `sentiment` | Antecedent | -1 to +1 | çok_negatif, negatif, nötr, pozitif, çok_pozitif |
| `panic` | Antecedent | 0-100 | yok, düşük, orta, yüksek, ekstrem |
| `trend` | Antecedent | -100 to +100 | güçlü_düşüş, düşüş, yatay, yükseliş, güçlü_yükseliş |
| `user_risk_tolerance` | Antecedent | 0-100 | konservatif, dengeli, agresif |
| `portfolio_exposure` | Antecedent | 0-100 | boş, düşük, orta, yüksek, aşırı |

#### Çıkış Değişkenleri (Consequent)

| Özellik | Tip | Aralık | Dilsel Değerler |
|---------|-----|--------|-----------------|
| `decision` | Consequent | 0-100 | güçlü_sat, sat, gözlemle, al, güçlü_al |
| `risk` | Consequent | 0-100 | çok_düşük, düşük, orta, yüksek, çok_yüksek |
| `position_size` | Consequent | 0-100 | sıfır, çok_küçük, küçük, orta, büyük, maksimum |
| `confidence` | Consequent | 0-100 | çok_düşük, düşük, orta, yüksek, çok_yüksek |

#### get_membership_info()

Üyelik fonksiyonu bilgilerini döndürür (UI için).

```python
def get_membership_info(self) -> dict
```

---

### FuzzyExplainer

XAI (Açıklanabilir AI) modülü.

```python
from src.fuzzy import FuzzyExplainer

explainer = FuzzyExplainer()
```

#### explain()

Karar için detaylı açıklama raporu üretir.

```python
def explain(self, result: dict) -> ExplanationReport
```

**Dönen Değer (ExplanationReport):**

```python
@dataclass
class ExplanationReport:
    decision: str
    decision_score: float
    summary: str
    key_factors: List[Tuple[str, float, str]]
    active_rules: List[RuleActivation]
    confidence_reason: str
    risk_reason: str
    recommendation: str
    timestamp: datetime
```

#### get_natural_language_explanation()

Doğal dil açıklaması üretir.

```python
def get_natural_language_explanation(self, result: dict) -> str
```

---

## src.data - Veri Modülü

```mermaid
flowchart LR
    subgraph DataModule["src.data"]
        API[CryptoAPI]
        IND[TechnicalIndicators]
        SENT[SentimentAnalyzer]
    end
    
    EXT1[(CoinGecko)] --> API
    EXT2[(Alternative.me)] --> API
    API --> IND
```

### CryptoAPI

Kripto para verilerini çeken API istemcisi.

```python
from src.data import CryptoAPI

api = CryptoAPI(timeout=30)
```

#### get_current_price()

Güncel fiyat bilgisini alır.

```python
def get_current_price(
    self,
    coin: str,              # 'bitcoin', 'ethereum', vb.
    currency: str = 'usd'
) -> dict
```

**Dönen Değer:**

```python
{
    'price': float,
    'change_24h': float,
    'volume_24h': float,
    'market_cap': float
}
```

#### get_price_history()

Tarihçe fiyat verisini alır.

```python
def get_price_history(
    self,
    coin: str,
    days: int = 30,         # 1-365
    currency: str = 'usd'
) -> pd.DataFrame
```

**Dönen Değer:** `price`, `volume`, `timestamp` sütunlu DataFrame

#### get_ohlc()

OHLC (Açılış, Yüksek, Düşük, Kapanış) verisini alır.

```python
def get_ohlc(
    self,
    coin: str,
    days: int = 30
) -> pd.DataFrame
```

#### get_fear_greed_index()

Fear & Greed Index değerini alır.

```python
def get_fear_greed_index(self) -> dict
```

**Dönen Değer:**

```python
{
    'value': int,               # 0-100
    'value_classification': str, # 'Extreme Fear', 'Fear', 'Neutral', 'Greed', 'Extreme Greed'
    'timestamp': str
}
```

---

### TechnicalIndicators

Teknik analiz göstergelerini hesaplar.

```python
from src.data import TechnicalIndicators

indicators = TechnicalIndicators()
```

#### calculate_rsi()

RSI hesaplar.

```python
def calculate_rsi(
    self,
    prices: Union[pd.Series, list, np.ndarray],
    period: int = 14
) -> float  # 0-100
```

#### calculate_volatility()

Volatilite hesaplar.

```python
def calculate_volatility(
    self,
    prices: Union[pd.Series, list],
    period: int = 20,
    method: str = 'std'  # 'std' veya 'atr'
) -> float  # 0-100
```

#### calculate_comprehensive_panic()

5 faktörlü kapsamlı panik seviyesi hesaplar.

```python
def calculate_comprehensive_panic(
    self,
    prices: pd.Series,
    volumes: pd.Series = None,
    rsi: float = None,
    volatility: float = None,
    fear_greed_index: float = 50
) -> dict
```

**Dönen Değer:**

```python
{
    'panic_level': float,      # 0-100
    'breakdown': dict,         # Faktör katkıları
    'volume_panic': float,
    'price_panic': float,
    'volatility_panic': float,
    'rsi_panic': float,
    'fear_panic': float
}
```

#### calculate_trend()

Trend skoru hesaplar.

```python
def calculate_trend(
    self,
    prices: pd.Series,
    short_period: int = 12,
    long_period: int = 26
) -> float  # -100 to +100
```

#### calculate_bollinger_bands()

Bollinger Bantları hesaplar.

```python
def calculate_bollinger_bands(
    self,
    prices: pd.Series,
    period: int = 20,
    std_dev: float = 2.0
) -> dict
```

**Dönen Değer:**

```python
{
    'upper': float,
    'middle': float,
    'lower': float,
    'bandwidth': float,
    'position': float  # -100 to +100 (alt banda göre pozisyon)
}
```

#### calculate_macd()

MACD hesaplar.

```python
def calculate_macd(
    self,
    prices: pd.Series,
    fast: int = 12,
    slow: int = 26,
    signal: int = 9
) -> dict
```

**Dönen Değer:**

```python
{
    'macd': float,
    'signal': float,
    'histogram': float,
    'trend': str  # 'bullish', 'bearish', 'neutral'
}
```

#### get_all_fuzzy_inputs()

Tüm bulanık mantık girdilerini hazırlar.

```python
def get_all_fuzzy_inputs(
    self,
    prices: pd.Series,
    volumes: pd.Series = None,
    fear_greed_index: float = 50
) -> dict
```

---

### SentimentAnalyzer

Duygu analizi yapar.

```python
from src.data import SentimentAnalyzer

analyzer = SentimentAnalyzer(analyzer_type='vader')  # veya 'textblob'
```

#### analyze()

Tek metin analiz eder.

```python
def analyze(self, text: str) -> float  # -1 to +1
```

#### analyze_batch()

Çoklu metin analiz eder.

```python
def analyze_batch(self, texts: List[str]) -> List[float]
```

#### get_aggregate_sentiment()

Toplam duygu skoru hesaplar.

```python
def get_aggregate_sentiment(self, texts: List[str]) -> dict
```

**Dönen Değer:**

```python
{
    'overall_score': float,    # -1 to +1
    'positive_ratio': float,   # 0-100
    'negative_ratio': float,   # 0-100
    'neutral_ratio': float,    # 0-100
    'label': str,              # 'Çok Negatif', 'Negatif', 'Nötr', 'Pozitif', 'Çok Pozitif'
    'emoji': str
}
```

---

## src.user - Kullanıcı Modülü

```mermaid
classDiagram
    class Database {
        <<Singleton>>
    }
    class Portfolio
    class PersonalRiskProfile
    class Trade
    class Position
    
    Database <-- Portfolio
    Database <-- PersonalRiskProfile
    Portfolio --> Trade
    Portfolio --> Position
```

### Database

SQLite veritabanı yöneticisi (Singleton).

```python
from src.user import get_database

db = get_database()
```

#### create_user()

Yeni kullanıcı oluşturur.

```python
def create_user(
    self,
    name: str,
    risk_level: RiskLevel = RiskLevel.MODERATE
) -> UserProfile
```

#### save_trade()

Trade kaydeder.

```python
def save_trade(self, trade: Trade, user_id: str) -> None
```

#### get_user_trades()

Kullanıcı trade'lerini getirir.

```python
def get_user_trades(
    self,
    user_id: str,
    coin: str = None,
    status: TradeStatus = None,
    limit: int = 100
) -> List[Trade]
```

---

### Portfolio

Portföy yönetimi.

```python
from src.user import get_portfolio

portfolio = get_portfolio()  # veya get_portfolio(user_id)
```

#### open_trade()

Yeni trade açar.

```python
def open_trade(
    self,
    coin: str,
    trade_type: TradeType,
    entry_price: float,
    quantity: float,
    signal_score: float = None,
    notes: str = ""
) -> Trade
```

#### close_trade()

Trade kapatır.

```python
def close_trade(
    self,
    trade_id: str,
    exit_price: float
) -> Optional[Trade]
```

#### get_fuzzy_inputs()

Bulanık mantık için portföy girdileri.

```python
def get_fuzzy_inputs(self) -> dict
```

**Dönen Değer:**

```python
{
    'portfolio_exposure': float,  # 0-100
    'trade_streak': int,          # -5 to +5
    'win_rate': float             # 0-100
}
```

---

### PersonalRiskProfile

Kişisel risk profili hesaplama.

```python
from src.user import get_risk_profile

profile = get_risk_profile()
```

#### get_risk_tolerance()

Risk toleransını döndürür (bulanık mantık için).

```python
def get_risk_tolerance(self) -> float  # 0-100
```

#### get_detailed_report()

Detaylı risk raporu.

```python
def get_detailed_report(self) -> dict
```

---

## 💡 Kullanım Örnekleri

### Tam Analiz Örneği

```python
from src.data import CryptoAPI, TechnicalIndicators
from src.fuzzy import AdvancedFuzzyTradingEngine, FuzzyExplainer
from src.user import get_portfolio, get_risk_profile

# 1. Veri Katmanı
api = CryptoAPI()
indicators = TechnicalIndicators()

# Veri çek
history = api.get_price_history('bitcoin', days=365)
prices = history['price']
volumes = history['volume']

# Göstergeleri hesapla
rsi = indicators.calculate_rsi(prices)
volatility = indicators.calculate_volatility(prices)
trend = indicators.calculate_trend(prices)

# Fear & Greed
fng = api.get_fear_greed_index()
sentiment = (fng['value'] - 50) / 50  # 0-100 -> -1 to +1

# Panik
panic = indicators.calculate_comprehensive_panic(
    prices, volumes, rsi, volatility, fng['value']
)

# 2. Kullanıcı Katmanı
portfolio = get_portfolio()
risk_profile = get_risk_profile()

exposure = portfolio.get_exposure_score()
risk_tolerance = risk_profile.get_risk_tolerance()

# 3. Bulanık Mantık
engine = AdvancedFuzzyTradingEngine()
explainer = FuzzyExplainer()

result = engine.evaluate(
    volatility=volatility,
    rsi=rsi,
    sentiment=sentiment,
    panic_level=panic['panic_level'],
    trend=trend,
    user_risk_tolerance=risk_tolerance,
    portfolio_exposure=exposure
)

# 4. XAI Açıklama
explanation = explainer.get_natural_language_explanation(result)
print(explanation)
```

### Basit Kullanım

```python
from src.fuzzy import AdvancedFuzzyTradingEngine

engine = AdvancedFuzzyTradingEngine()

# Varsayılan değerlerle
result = engine.evaluate_simple(
    volatility=30,
    rsi=35,
    sentiment=0.2,
    panic_level=25
)

print(f"Karar: {result['decision']}")
print(f"Öneri: {engine.get_recommendation_text(result)}")
```

---

## 🔗 Hata Kodları

| Hata | Açıklama |
|------|----------|
| `ValueError` | Giriş değeri aralık dışında |
| `ConnectionError` | API bağlantı hatası |
| `TimeoutError` | API zaman aşımı |
| `sqlite3.Error` | Veritabanı hatası |

---

## 📊 Rate Limiting

| API | Limit | Bekleme |
|-----|-------|---------|
| CoinGecko | 10-50 req/min | 1.5 saniye |
| Alternative.me | 100 req/gün | Yok |
