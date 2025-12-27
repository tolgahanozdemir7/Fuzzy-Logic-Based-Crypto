# 🏗️ Sistem Mimarisi

> Bulanık Mantık Kripto Al/Sat Sisteminin detaylı teknik mimarisi

---

## 📋 İçindekiler

- [Mimari Genel Bakış](#-mimari-genel-bakış)
- [Katman Mimarisi](#-katman-mimarisi)
- [Veri Akışı](#-veri-akışı)
- [Sınıf Diyagramları](#-sınıf-diyagramları)
- [Modül Bağımlılıkları](#-modül-bağımlılıkları)
- [Dizin Yapısı](#-dizin-yapısı)

---

## 🎯 Mimari Genel Bakış

Sistem, **4 katmanlı mimari** üzerine inşa edilmiştir:

```mermaid
graph TB
    subgraph presentation["🖥️ SUNUM KATMANI"]
        UI[Streamlit Dashboard]
        CLI[Command Line Interface]
    end
    
    subgraph business["⚙️ İŞ KATMANI"]
        subgraph fuzzy["Bulanık Mantık Motoru"]
            VARS[Variables<br/>7 Giriş, 4 Çıkış]
            RULES[Rules<br/>59 IF-THEN]
            ENGINE[Engine<br/>Inference]
            EXPLAINER[Explainer<br/>XAI]
        end
    end
    
    subgraph data["📊 VERİ KATMANI"]
        API[CryptoAPI]
        IND[TechnicalIndicators]
        SENT[SentimentAnalyzer]
    end
    
    subgraph persistence["💾 KALICILIK KATMANI"]
        subgraph user["Kullanıcı Yönetimi"]
            DB[(SQLite)]
            PORTFOLIO[Portfolio]
            RISK[RiskProfile]
        end
    end
    
    UI --> ENGINE
    CLI --> ENGINE
    ENGINE --> VARS
    ENGINE --> RULES
    ENGINE --> EXPLAINER
    ENGINE --> API
    ENGINE --> IND
    ENGINE --> SENT
    PORTFOLIO --> DB
    RISK --> DB
    UI --> PORTFOLIO
    UI --> RISK
```

---

## 📦 Katman Mimarisi

### 1. Sunum Katmanı (Presentation Layer)

```mermaid
flowchart LR
    subgraph Presentation["Sunum Katmanı"]
        direction TB
        A[main.py<br/>CLI Entry Point]
        B[dashboard.py<br/>Streamlit UI]
        
        A --> |"run"| B
        A --> |"analyze"| C[Tek Seferlik Analiz]
        A --> |"demo"| D[Demo Senaryoları]
        A --> |"test"| E[Test Suite]
    end
```

| Bileşen | Dosya | Satır | Sorumluluk |
|---------|-------|-------|------------|
| CLI | `main.py` | 248 | Argparse ile komut yönetimi |
| Dashboard | `dashboard.py` | 1370 | Streamlit web arayüzü |

### 2. İş Katmanı (Business Layer)

```mermaid
flowchart TB
    subgraph FuzzyEngine["Bulanık Mantık Motoru"]
        direction LR
        V[AdvancedFuzzyVariables]
        R[AdvancedFuzzyRules]
        E[AdvancedFuzzyTradingEngine]
        X[FuzzyExplainer]
        
        V --> |"değişkenler"| R
        R --> |"kontrol sistemi"| E
        E --> |"sonuç"| X
    end
    
    subgraph Variables["7 Giriş Değişkeni"]
        I1[volatility: 0-100]
        I2[rsi: 0-100]
        I3[sentiment: -1 to +1]
        I4[panic: 0-100]
        I5[trend: -100 to +100]
        I6[user_risk_tolerance: 0-100]
        I7[portfolio_exposure: 0-100]
    end
    
    subgraph Outputs["4 Çıkış Değişkeni"]
        O1[decision: 0-100]
        O2[risk: 0-100]
        O3[position_size: 0-100]
        O4[confidence: 0-100]
    end
    
    Variables --> V
    E --> Outputs
```

### 3. Veri Katmanı (Data Layer)

```mermaid
flowchart LR
    subgraph External["Harici Kaynaklar"]
        CG[CoinGecko API]
        AM[Alternative.me API]
    end
    
    subgraph DataLayer["Veri Katmanı"]
        direction TB
        CAPI[CryptoAPI<br/>543 satır]
        TI[TechnicalIndicators<br/>692 satır]
        SA[SentimentAnalyzer<br/>376 satır]
    end
    
    subgraph Outputs["Çıkışlar"]
        P[Fiyat Verileri]
        FG[Fear & Greed Index]
        RSI[RSI, Volatilite]
        PANIC[Panik Seviyesi]
        SENT[Duygu Skoru]
    end
    
    CG --> CAPI
    AM --> CAPI
    CAPI --> P
    CAPI --> FG
    P --> TI
    TI --> RSI
    TI --> PANIC
    SA --> SENT
```

### 4. Kalıcılık Katmanı (Persistence Layer)

```mermaid
erDiagram
    USERS {
        text id PK
        text name
        text risk_level
        text created_at
        text settings
    }
    
    TRADES {
        text id PK
        text user_id FK
        text coin
        text type
        real entry_price
        real quantity
        text timestamp
        real exit_price
        text exit_timestamp
        real pnl
        text status
        real signal_score
    }
    
    SETTINGS {
        text key PK
        text value
        text updated_at
    }
    
    MARKET_SNAPSHOTS {
        int id PK
        text coin
        text timestamp
        real price
        real rsi
        real volatility
        text decision
        real decision_score
    }
    
    USERS ||--o{ TRADES : "has many"
```

---

## 🔄 Veri Akışı

### Ana Analiz Akışı

```mermaid
sequenceDiagram
    autonumber
    participant U as Kullanıcı
    participant D as Dashboard
    participant API as CryptoAPI
    participant IND as Indicators
    participant E as FuzzyEngine
    participant X as Explainer
    
    U->>D: Analiz Yap
    D->>API: get_price_history(coin, 365)
    API-->>D: prices, volumes
    
    D->>API: get_fear_greed_index()
    API-->>D: fng_value
    
    D->>IND: calculate_rsi(prices)
    IND-->>D: rsi
    
    D->>IND: calculate_volatility(prices)
    IND-->>D: volatility
    
    D->>IND: calculate_trend(prices)
    IND-->>D: trend
    
    D->>IND: calculate_comprehensive_panic(...)
    IND-->>D: panic_level
    
    D->>E: evaluate(all_inputs)
    
    Note over E: Fuzzification
    Note over E: Rule Activation
    Note over E: Defuzzification
    
    E-->>D: result{decision, risk, position, confidence}
    
    D->>X: explain(result)
    X-->>D: explanation_report
    
    D-->>U: Dashboard Görüntüle
```

### Bulanık Çıkarım Süreci

```mermaid
flowchart TB
    subgraph Input["1️⃣ GİRİŞ"]
        I[Crisp Değerler<br/>volatility=35, rsi=28, ...]
    end
    
    subgraph Fuzzification["2️⃣ BULANIKLAŞTIRMA"]
        F1[Üyelik Derecesi Hesapla]
        F2["volatility.dusuk = 0.7<br/>volatility.orta = 0.3"]
        F1 --> F2
    end
    
    subgraph Rules["3️⃣ KURAL AKTİVASYONU"]
        R1[59 Kural Değerlendir]
        R2["IF RSI=asiri_satim AND<br/>sentiment=pozitif<br/>THEN decision=guclu_al"]
        R1 --> R2
    end
    
    subgraph Aggregation["4️⃣ BİRLEŞTİRME"]
        A1[Aktif Kural Çıkışlarını Birleştir]
        A2[Sonuç Üyelik Fonksiyonu]
        A1 --> A2
    end
    
    subgraph Defuzz["5️⃣ DURULLAŞTIRMA"]
        D1[Centroid Yöntemi]
        D2["decision_score = 72.5"]
        D1 --> D2
    end
    
    subgraph Output["6️⃣ ÇIKIŞ"]
        O["decision = 'AL'<br/>risk = 'DÜŞÜK'<br/>position = 'ORTA'<br/>confidence = 'YÜKSEK'"]
    end
    
    Input --> Fuzzification --> Rules --> Aggregation --> Defuzz --> Output
```

---

## 🧩 Sınıf Diyagramları

### Bulanık Mantık Modülü

```mermaid
classDiagram
    class AdvancedFuzzyVariables {
        +volatility: Antecedent
        +rsi: Antecedent
        +sentiment: Antecedent
        +panic: Antecedent
        +trend: Antecedent
        +user_risk_tolerance: Antecedent
        +portfolio_exposure: Antecedent
        +decision: Consequent
        +risk: Consequent
        +position_size: Consequent
        +confidence: Consequent
        +get_all_variables() dict
        +get_input_count() int
        +get_output_count() int
        +get_membership_info() dict
    }
    
    class AdvancedFuzzyRules {
        +variables: AdvancedFuzzyVariables
        +rules: List~Rule~
        +control_system: ControlSystem
        +get_rule_count() int
        +get_rules_by_category() dict
        +get_rules_description() list
    }
    
    class AdvancedFuzzyTradingEngine {
        +variables: AdvancedFuzzyVariables
        +fuzzy_rules: AdvancedFuzzyRules
        +simulation: ControlSystemSimulation
        +evaluate(...) dict
        +evaluate_simple(...) dict
        +get_recommendation_text(result) str
        +get_rule_count() int
    }
    
    class FuzzyExplainer {
        +FACTOR_EXPLANATIONS: dict
        +DECISION_EXPLANATIONS: dict
        +explain(result) ExplanationReport
        +get_natural_language_explanation(result) str
    }
    
    AdvancedFuzzyVariables <-- AdvancedFuzzyRules
    AdvancedFuzzyRules <-- AdvancedFuzzyTradingEngine
    AdvancedFuzzyTradingEngine --> FuzzyExplainer
```

### Veri Modülü

```mermaid
classDiagram
    class CryptoAPI {
        +session: Session
        +timeout: int
        +get_current_price(coin) dict
        +get_price_history(coin, days) DataFrame
        +get_ohlc(coin, days) DataFrame
        +get_market_data(coin) dict
        +get_fear_greed_index() dict
        +calculate_volume_spike(coin) dict
    }
    
    class TechnicalIndicators {
        +DEFAULT_RSI_PERIOD: int
        +DEFAULT_VOLATILITY_PERIOD: int
        +calculate_rsi(prices) float
        +calculate_volatility(prices) float
        +calculate_volume_spike(volumes) dict
        +calculate_comprehensive_panic(...) dict
        +calculate_trend(prices) float
        +calculate_bollinger_bands(prices) dict
        +calculate_macd(prices) dict
        +get_all_fuzzy_inputs(prices, volumes) dict
    }
    
    class SentimentAnalyzer {
        +CRYPTO_POSITIVE: list
        +CRYPTO_NEGATIVE: list
        +analyzer_type: str
        +analyze(text) float
        +analyze_batch(texts) list
        +get_aggregate_sentiment(texts) dict
        +get_sentiment_label(score) str
    }
    
    CryptoAPI --> TechnicalIndicators : feeds data
    SentimentAnalyzer --> CryptoAPI : optional integration
```

### Kullanıcı Modülü

```mermaid
classDiagram
    class Database {
        -_instance: Database
        +db_path: str
        +get_connection() Connection
        +create_user(name) UserProfile
        +get_user(id) UserProfile
        +save_trade(trade, user_id)
        +get_user_trades(user_id) List~Trade~
        +get_trade_statistics(user_id) dict
    }
    
    class Portfolio {
        +user_id: str
        +positions: Dict~Position~
        +open_trade(...) Trade
        +close_trade(trade_id, price) Trade
        +get_exposure_score() float
        +get_fuzzy_inputs() dict
    }
    
    class PersonalRiskProfile {
        +user_id: str
        +calculate_risk_metrics() RiskMetrics
        +get_risk_tolerance() float
        +get_recommended_position_size(capital) float
    }
    
    class Trade {
        +id: str
        +coin: str
        +type: TradeType
        +entry_price: float
        +quantity: float
        +close(exit_price)
        +to_dict() dict
    }
    
    Database <-- Portfolio
    Database <-- PersonalRiskProfile
    Portfolio --> Trade : manages
```

---

## 🔗 Modül Bağımlılıkları

```mermaid
graph LR
    subgraph External["Harici Kütüphaneler"]
        SKF[scikit-fuzzy]
        NP[numpy]
        PD[pandas]
        ST[streamlit]
        PL[plotly]
        RQ[requests]
        VD[vaderSentiment]
        SQ[sqlite3]
    end
    
    subgraph Internal["İç Modüller"]
        direction TB
        DATA[src/data]
        FUZZY[src/fuzzy]
        UI[src/ui]
        USER[src/user]
    end
    
    SKF --> FUZZY
    NP --> DATA
    NP --> FUZZY
    PD --> DATA
    ST --> UI
    PL --> UI
    RQ --> DATA
    VD --> DATA
    SQ --> USER
    
    DATA --> FUZZY
    DATA --> UI
    FUZZY --> UI
    USER --> UI
    USER --> FUZZY
```

---

## 📁 Dizin Yapısı

```
fuzzy/
├── 📄 main.py                    # CLI giriş noktası
├── 📄 requirements.txt           # Bağımlılıklar
├── 📄 LICENSE                    # MIT Lisansı
├── 📄 README.md                  # Proje tanımı
│
├── 📁 src/                       # Kaynak kod
│   ├── 📄 __init__.py
│   │
│   ├── 📁 data/                  # Veri modülleri
│   │   ├── 📄 __init__.py
│   │   ├── 📄 crypto_api.py      # API entegrasyonu
│   │   ├── 📄 indicators.py      # Teknik göstergeler
│   │   └── 📄 sentiment.py       # Duygu analizi
│   │
│   ├── 📁 fuzzy/                 # Bulanık mantık
│   │   ├── 📄 __init__.py
│   │   ├── 📄 variables.py       # Değişkenler
│   │   ├── 📄 rules.py           # Kurallar
│   │   ├── 📄 engine.py          # Çıkarım motoru
│   │   └── 📄 explainer.py       # XAI açıklayıcı
│   │
│   ├── 📁 ui/                    # Kullanıcı arayüzü
│   │   ├── 📄 __init__.py
│   │   └── 📄 dashboard.py       # Streamlit dashboard
│   │
│   └── 📁 user/                  # Kullanıcı yönetimi
│       ├── 📄 __init__.py
│       ├── 📄 models.py          # Veri modelleri
│       ├── 📄 database.py        # SQLite yönetimi
│       ├── 📄 portfolio.py       # Portföy yönetimi
│       └── 📄 risk_profile.py    # Risk profili
│
├── 📁 tests/                     # Test dosyaları
│   ├── 📄 __init__.py
│   ├── 📄 test_fuzzy_engine.py
│   └── 📄 test_indicators.py
│
├── 📁 docs/                      # Dokümantasyon
│   ├── 📄 README.md
│   ├── 📄 ARCHITECTURE.md
│   ├── 📄 API_REFERENCE.md
│   ├── 📄 FUZZY_LOGIC.md
│   ├── 📄 INTEGRATIONS.md
│   └── 📄 DEPLOYMENT.md
│
└── 📁 data/                      # Veritabanı (oluşturulur)
    └── 📄 user_data.db
```

---

## 🔒 Güvenlik Notları

1. **API Rate Limiting**: CoinGecko API için 1.5 saniye bekleme süresi
2. **Veritabanı**: SQLite dosyası yerel dizinde saklanır
3. **Hassas Veri**: API anahtarı gerektirmez (ücretsiz API'lar)
4. **Input Validation**: Tüm giriş değerleri aralık kontrolünden geçer

---

## 📈 Performans Özellikleri

| Metrik | Değer |
|--------|-------|
| Ortalama analiz süresi | ~2-3 saniye |
| Bellek kullanımı | ~150 MB |
| API çağrı sayısı/analiz | 2-3 |
| Kural değerlendirme süresi | <100ms |
