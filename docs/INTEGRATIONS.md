# 🔌 Entegrasyonlar

> Harici API'lar, veritabanı ve üçüncü parti kütüphane entegrasyonları

---

## 📋 İçindekiler

- [Genel Bakış](#-genel-bakış)
- [CoinGecko API](#-coingecko-api)
- [Alternative.me API](#-alternativeme-api)
- [SQLite Veritabanı](#-sqlite-veritabanı)
- [VADER Sentiment](#-vader-sentiment)
- [scikit-fuzzy](#-scikit-fuzzy)
- [Streamlit](#-streamlit)
- [Hata Yönetimi](#-hata-yönetimi)

---

## 🌐 Genel Bakış

Sistem, çeşitli harici servislerle entegre çalışır:

```mermaid
flowchart TB
    subgraph External["🌐 Harici Servisler"]
        CG[("CoinGecko API<br/>Fiyat & Piyasa")]
        AM[("Alternative.me<br/>Fear & Greed")]
    end
    
    subgraph Internal["📦 Dahili Bileşenler"]
        API["CryptoAPI"]
        IND["TechnicalIndicators"]
        SENT["SentimentAnalyzer"]
    end
    
    subgraph Storage["💾 Depolama"]
        DB[(SQLite)]
    end
    
    subgraph Libraries["📚 Kütüphaneler"]
        SKF["scikit-fuzzy"]
        VD["vaderSentiment"]
        ST["Streamlit"]
        PL["Plotly"]
    end
    
    CG --> |REST API| API
    AM --> |REST API| API
    API --> IND
    VD --> SENT
    SKF --> |Fuzzy Logic| ENGINE[Engine]
    ST --> |Web UI| DASH[Dashboard]
    PL --> |Grafik| DASH
    API --> DB
    
    style External fill:#e3f2fd
    style Storage fill:#fff3e0
    style Libraries fill:#f3e5f5
```

### Entegrasyon Özeti

| Servis | Tip | Amaç | Rate Limit |
|--------|-----|------|------------|
| CoinGecko | REST API | Fiyat, hacim, piyasa verisi | 10-50 req/min |
| Alternative.me | REST API | Fear & Greed Index | ~100 req/gün |
| SQLite | Yerel DB | Kullanıcı verileri | Sınırsız |
| VADER | Kütüphane | Duygu analizi | Sınırsız |
| scikit-fuzzy | Kütüphane | Bulanık mantık | Sınırsız |
| Streamlit | Framework | Web dashboard | Sınırsız |

---

## 🦎 CoinGecko API

### Genel Bilgi

| Özellik | Değer |
|---------|-------|
| **Base URL** | `https://api.coingecko.com/api/v3` |
| **Kimlik Doğrulama** | Gerekli değil (ücretsiz plan) |
| **Rate Limit** | 10-50 istek/dakika |
| **Yanıt Formatı** | JSON |

### Entegrasyon Mimarisi

```mermaid
sequenceDiagram
    autonumber
    participant App as Uygulama
    participant API as CryptoAPI
    participant RL as Rate Limiter
    participant CG as CoinGecko
    
    App->>API: get_price_history('bitcoin', 365)
    API->>RL: rate_limit_check()
    RL-->>API: OK (1.5s bekleme)
    API->>CG: GET /coins/bitcoin/market_chart
    CG-->>API: {prices, volumes, market_caps}
    API->>API: DataFrame'e dönüştür
    API-->>App: pd.DataFrame
```

### Kullanılan Endpoint'ler

#### 1. Güncel Fiyat
```http
GET /simple/price
```

| Parametre | Tip | Zorunlu | Açıklama |
|-----------|-----|---------|----------|
| `ids` | string | ✓ | Coin ID (bitcoin, ethereum, vb.) |
| `vs_currencies` | string | ✓ | Para birimi (usd, eur, vb.) |
| `include_24hr_change` | boolean | ✗ | 24 saatlik değişim |
| `include_market_cap` | boolean | ✗ | Piyasa değeri |
| `include_24hr_vol` | boolean | ✗ | 24 saatlik hacim |

**Örnek İstek:**
```python
response = requests.get(
    "https://api.coingecko.com/api/v3/simple/price",
    params={
        "ids": "bitcoin",
        "vs_currencies": "usd",
        "include_24hr_change": "true",
        "include_market_cap": "true",
        "include_24hr_vol": "true"
    }
)
```

**Örnek Yanıt:**
```json
{
    "bitcoin": {
        "usd": 42500.0,
        "usd_24h_change": 2.5,
        "usd_market_cap": 830000000000,
        "usd_24h_vol": 25000000000
    }
}
```

#### 2. Fiyat Geçmişi
```http
GET /coins/{id}/market_chart
```

| Parametre | Tip | Zorunlu | Açıklama |
|-----------|-----|---------|----------|
| `id` | string | ✓ | Coin ID |
| `vs_currency` | string | ✓ | Para birimi |
| `days` | int | ✓ | Gün sayısı (1-365) |

**Örnek Yanıt:**
```json
{
    "prices": [[1640000000000, 42500], [1640086400000, 43100], ...],
    "market_caps": [[1640000000000, 830e9], ...],
    "total_volumes": [[1640000000000, 25e9], ...]
}
```

#### 3. OHLC Verisi
```http
GET /coins/{id}/ohlc
```

| Parametre | Tip | Değerler |
|-----------|-----|----------|
| `days` | int | 1, 7, 14, 30, 90, 180, 365, max |

#### 4. Detaylı Piyasa Verisi
```http
GET /coins/{id}
```

### Rate Limiting Stratejisi

```mermaid
flowchart TB
    subgraph RateLimiter["Rate Limiter"]
        A[İstek Geldi]
        B{Son istekten<br/>1.5s geçti mi?}
        C[Bekle]
        D[İsteği Gönder]
        E[Timestamp Güncelle]
    end
    
    A --> B
    B --> |Hayır| C
    C --> B
    B --> |Evet| D
    D --> E
```

**Uygulama Kodu:**
```python
def _rate_limit(self):
    """Rate limiting uygular."""
    elapsed = time.time() - self._last_request_time
    if elapsed < self._rate_limit_delay:
        time.sleep(self._rate_limit_delay - elapsed)
    self._last_request_time = time.time()
```

### Desteklenen Coinler

```python
POPULAR_COINS = {
    'bitcoin': 'BTC',
    'ethereum': 'ETH',
    'solana': 'SOL',
    'cardano': 'ADA',
    'ripple': 'XRP',
    'polkadot': 'DOT',
    'avalanche-2': 'AVAX'
}
```

---

## 😱 Alternative.me API

### Genel Bilgi

| Özellik | Değer |
|---------|-------|
| **Base URL** | `https://api.alternative.me` |
| **Kimlik Doğrulama** | Gerekli değil |
| **Güncelleme Sıklığı** | Günlük |

### Fear & Greed Index

Kripto piyasası için korku ve açgözlülük endeksi.

```mermaid
graph LR
    subgraph FGIndex["Fear & Greed Index"]
        F1["0-25<br/>😱 Extreme Fear"]
        F2["25-45<br/>😰 Fear"]
        F3["45-55<br/>😐 Neutral"]
        F4["55-75<br/>😊 Greed"]
        F5["75-100<br/>🤑 Extreme Greed"]
    end
    
    F1 --> F2 --> F3 --> F4 --> F5
```

### Endpoint

```http
GET /fng/
```

| Parametre | Tip | Varsayılan | Açıklama |
|-----------|-----|------------|----------|
| `limit` | int | 1 | Kaç günlük veri |
| `format` | string | json | Yanıt formatı |
| `date_format` | string | - | Tarih formatı |

**Örnek İstek:**
```python
response = requests.get(
    "https://api.alternative.me/fng/",
    params={"limit": 1, "format": "json"}
)
```

**Örnek Yanıt:**
```json
{
    "name": "Fear and Greed Index",
    "data": [
        {
            "value": "38",
            "value_classification": "Fear",
            "timestamp": "1703635200",
            "time_until_update": "43200"
        }
    ]
}
```

### Sentiment Dönüşümü

Fear & Greed değeri, bulanık mantık için sentiment skoruna dönüştürülür:

```mermaid
flowchart LR
    FG["F&G Index<br/>0-100"]
    NORM["Normalizasyon<br/>(value-50)/50"]
    SENT["Sentiment<br/>-1 to +1"]
    
    FG --> NORM --> SENT
    
    subgraph Examples
        E1["F&G=0 → -1.0"]
        E2["F&G=50 → 0.0"]
        E3["F&G=100 → +1.0"]
    end
```

---

## 💾 SQLite Veritabanı

### Veritabanı Konumu

```
fuzzy/
└── data/
    └── user_data.db
```

### Tablo Şeması

```mermaid
erDiagram
    USERS {
        text id PK "UUID"
        text name "Not Null"
        text risk_level "moderate"
        text created_at "ISO8601"
        text settings "JSON"
    }
    
    TRADES {
        text id PK "UUID"
        text user_id FK "USER.id"
        text coin "bitcoin, ethereum"
        text type "buy, sell"
        real entry_price "Not Null"
        real quantity "Not Null"
        text timestamp "ISO8601"
        real exit_price "Nullable"
        text exit_timestamp "Nullable"
        real pnl "Nullable"
        real pnl_percentage "Nullable"
        text status "open, closed"
        text notes ""
        real signal_score "0-100"
        int actual_outcome "-1, 0, 1"
    }
    
    SETTINGS {
        text key PK
        text value "Not Null"
        text updated_at "ISO8601"
    }
    
    MARKET_SNAPSHOTS {
        int id PK "Auto Increment"
        text coin "Not Null"
        text timestamp "ISO8601"
        real price
        real rsi
        real volatility
        real sentiment
        real panic_level
        text decision
        real decision_score
        real risk_score
    }
    
    USERS ||--o{ TRADES : "sahip"
```

### İndeksler

```sql
CREATE INDEX idx_trades_user ON trades(user_id);
CREATE INDEX idx_trades_coin ON trades(coin);
CREATE INDEX idx_trades_timestamp ON trades(timestamp);
CREATE INDEX idx_snapshots_coin ON market_snapshots(coin);
```

### Bağlantı Yönetimi

```mermaid
sequenceDiagram
    participant App as Uygulama
    participant DB as Database
    participant Conn as Connection
    
    App->>DB: get_connection()
    DB->>Conn: sqlite3.connect()
    Conn-->>DB: connection
    DB-->>App: yield connection
    
    Note over App: İşlemler...
    
    alt Başarılı
        App->>DB: context exit
        DB->>Conn: commit()
    else Hata
        App->>DB: exception
        DB->>Conn: rollback()
    end
    
    DB->>Conn: close()
```

### Singleton Pattern

```python
class Database:
    _instance = None
    
    def __new__(cls, db_path: str = None):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance
```

---

## 💭 VADER Sentiment

### Genel Bilgi

VADER (Valence Aware Dictionary and sEntiment Reasoner), sosyal medya metinleri için optimize edilmiş duygu analizi kütüphanesidir.

### Özel Kripto Lexicon

Standart VADER'a ek olarak kripto-spesifik terimler eklenmiştir:

```mermaid
graph TB
    subgraph Positive["🟢 Pozitif Terimler (38)"]
        P1["bullish, moon, hodl"]
        P2["pump, breakout, rally"]
        P3["adoption, partnership"]
        P4["all-time-high, ATH"]
    end
    
    subgraph Negative["🔴 Negatif Terimler (35)"]
        N1["bearish, dump, crash"]
        N2["scam, rug-pull, hack"]
        N3["ban, regulation, FUD"]
        N4["liquidation, capitulation"]
    end
```

### Entegrasyon

```python
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer

class SentimentAnalyzer:
    CRYPTO_POSITIVE = [
        'bullish', 'moon', 'hodl', 'pump', 'breakout',
        'rally', 'adoption', 'partnership', 'bull run',
        'accumulation', 'diamond hands', 'to the moon'
        # ... 38 terim
    ]
    
    CRYPTO_NEGATIVE = [
        'bearish', 'dump', 'crash', 'scam', 'rug pull',
        'hack', 'ban', 'FUD', 'liquidation', 'capitulation'
        # ... 35 terim
    ]
```

### Analiz Akışı

```mermaid
flowchart TB
    T["Ham Metin"]
    P["Ön İşleme<br/>(lowercase, clean)"]
    L["Kripto Lexicon<br/>Uygula"]
    V["VADER Analizi"]
    S["Skor<br/>-1 to +1"]
    
    T --> P --> L --> V --> S
```

---

## 🔧 scikit-fuzzy

### Kullanılan Bileşenler

```mermaid
graph TB
    subgraph skfuzzy["scikit-fuzzy"]
        A["Antecedent<br/>(Giriş Değişkeni)"]
        C["Consequent<br/>(Çıkış Değişkeni)"]
        R["Rule<br/>(Kural)"]
        CS["ControlSystem"]
        CSS["ControlSystemSimulation"]
    end
    
    A --> R
    C --> R
    R --> CS
    CS --> CSS
```

### Üyelik Fonksiyonu Tipleri

| Fonksiyon | skfuzzy | Kullanım |
|-----------|---------|----------|
| Trapez | `trapmf` | Çoğu değişken |
| Üçgen | `trimf` | Merkez değerler |
| Gauss | `gaussmf` | Pürüzsüz geçişler |

### Örnek Kullanım

```python
import skfuzzy as fuzz
from skfuzzy import control as ctrl
import numpy as np

# Değişken tanımla
volatility = ctrl.Antecedent(np.arange(0, 101, 1), 'volatility')

# Üyelik fonksiyonları
volatility['düşük'] = fuzz.trapmf(volatility.universe, [0, 0, 20, 40])
volatility['orta'] = fuzz.trapmf(volatility.universe, [30, 40, 60, 70])
volatility['yüksek'] = fuzz.trapmf(volatility.universe, [60, 80, 100, 100])

# Kural
rule = ctrl.Rule(
    volatility['düşük'] & rsi['aşırı_satım'],
    decision['al']
)

# Kontrol sistemi
system = ctrl.ControlSystem([rule])
simulation = ctrl.ControlSystemSimulation(system)

# Değerlendirme
simulation.input['volatility'] = 25
simulation.input['rsi'] = 28
simulation.compute()
print(simulation.output['decision'])
```

---

## 📊 Streamlit

### Dashboard Yapısı

```mermaid
graph TB
    subgraph Layout["Sayfa Yapısı"]
        H["Header Banner"]
        M["Market Stats"]
        D["Decision Panel"]
        I["Input Variables"]
        T["Tabs"]
    end
    
    subgraph Tabs["Tab İçerikleri"]
        T1["📈 Grafik"]
        T2["📊 Teknik Analiz"]
        T3["🔥 Aktif Kurallar"]
        T4["📝 Detaylı Rapor"]
    end
    
    H --> M --> D --> I --> T
    T --> T1
    T --> T2
    T --> T3
    T --> T4
```

### Session State Yönetimi

```python
def init_session():
    defaults = {
        'engine': None,
        'explainer': None,
        'api': None,
        'indicators': None,
        'coin_id': 'bitcoin',
        'result': None,
        'data': None,
        'last_update': None,
        'risk_tolerance': 50,
        'exposure': 25
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v
```

### CSS Theming

Dashboard, özel CSS ile dark theme kullanır:

```css
.stApp {
    background: linear-gradient(180deg, #05050a 0%, #0a0a15 50%, #0f0f1a 100%);
}
```

---

## 🔥 Hata Yönetimi

### Hata Kategorileri

```mermaid
flowchart TB
    subgraph Errors["Hata Tipleri"]
        E1["API Hataları"]
        E2["Rate Limit"]
        E3["Veri Hataları"]
        E4["DB Hataları"]
    end
    
    subgraph Handling["Yönetim"]
        H1["Retry Mekanizması"]
        H2["Varsayılan Değerler"]
        H3["Graceful Degradation"]
        H4["Rollback"]
    end
    
    E1 --> H1
    E2 --> H2
    E3 --> H2
    E4 --> H4
```

### API Hata Yönetimi

```python
def _make_request(self, endpoint: str, params: dict = None) -> dict:
    try:
        self._rate_limit()
        response = self.session.get(
            f"{self.COINGECKO_BASE}{endpoint}",
            params=params,
            timeout=self.timeout
        )
        response.raise_for_status()
        return response.json()
    except requests.Timeout:
        raise TimeoutError(f"API timeout: {endpoint}")
    except requests.HTTPError as e:
        if e.response.status_code == 429:
            # Rate limit - bekle ve tekrar dene
            time.sleep(60)
            return self._make_request(endpoint, params)
        raise
    except Exception as e:
        raise ConnectionError(f"API error: {e}")
```

### Mock API'lar (Test için)

```python
class MockCryptoAPI:
    """Test ortamı için mock API."""
    
    def get_current_price(self, coin: str, currency: str = 'usd'):
        return {
            'price': 42500.0,
            'change_24h': 2.5,
            'volume_24h': 25e9,
            'market_cap': 830e9
        }
    
    def get_fear_greed_index(self):
        return {
            'value': 50,
            'value_classification': 'Neutral'
        }
```

---

## 📝 Entegrasyon Kontrol Listesi

Yeni entegrasyon eklerken kontrol edin:

- [ ] Rate limiting uygulandı mı?
- [ ] Hata yönetimi eklendi mi?
- [ ] Mock versiyon mevcut mu?
- [ ] Timeout yapılandırıldı mı?
- [ ] Loglama eklendi mi?
- [ ] Dokümantasyon güncellendi mi?
