# 🎯 Bulanık Mantık Kripto Al/Sat Sistemi - Tüm Diyagramlar

> Tüm sistem diyagramlarının tek bir dokümanda birleştirilmiş hali

---

## 📋 İçindekiler

1. [Genel Sistem Akışı](#-genel-sistem-akışı)
2. [Mimari Diyagramları](#-mimari-diyagramları)
3. [Bulanık Mantık Diyagramları](#-bulanık-mantık-diyagramları)
4. [Entegrasyon Diyagramları](#-entegrasyon-diyagramları)
5. [API Referans Diyagramları](#-api-referans-diyagramları)
6. [Deployment Diyagramları](#-deployment-diyagramları)

---

# 🎯 GENEL SİSTEM AKIŞI

## Ana Sistem Akışı

```mermaid
flowchart LR
    subgraph Inputs["📥 7 Giriş"]
        A1[RSI]
        A2[Volatilite]
        A3[Trend]
        A4[Duygu]
        A5[Panik]
        A6[Risk Toleransı]
        A7[Portföy Durumu]
    end
    
    subgraph Engine["⚙️ Bulanık Motor"]
        B1[59 IF-THEN Kuralı]
        B2[Centroid Defuzzification]
    end
    
    subgraph Outputs["📤 4 Çıkış"]
        C1[Karar]
        C2[Risk]
        C3[Pozisyon]
        C4[Güven]
    end
    
    Inputs --> Engine --> Outputs
```

---

# 🏗️ MİMARİ DİYAGRAMLARI

## 1. 4 Katmanlı Mimari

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

## 2. Sunum Katmanı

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

## 3. İş Katmanı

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

## 4. Veri Katmanı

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

## 5. Veritabanı ER Diyagramı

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

## 6. Ana Analiz Akışı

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

## 7. Bulanık Çıkarım Süreci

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

## 8. Bulanık Mantık Modülü Sınıf Diyagramı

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

## 9. Veri Modülü Sınıf Diyagramı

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

## 10. Kullanıcı Modülü Sınıf Diyagramı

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

## 11. Modül Bağımlılıkları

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

# 🧠 BULANIK MANTIK DİYAGRAMLARI

## 1. Klasik vs Bulanık Mantık

```mermaid
flowchart LR
    subgraph Classical["Klasik Mantık"]
        C1["RSI = 35"]
        C2["Düşük? ✗"]
        C3["Normal? ✓"]
        C1 --> C2
        C1 --> C3
    end
    
    subgraph Fuzzy["Bulanık Mantık"]
        F1["RSI = 35"]
        F2["Düşük: 0.4"]
        F3["Normal: 0.6"]
        F1 --> F2
        F1 --> F3
    end
```

## 2. 7 Giriş Değişkeni

```mermaid
graph TB
    subgraph Market["📊 Piyasa Verileri"]
        V1[Volatilite<br/>0-100]
        V2[RSI<br/>0-100]
        V3[Sentiment<br/>-1 to +1]
        V4[Panic<br/>0-100]
        V5[Trend<br/>-100 to +100]
    end
    
    subgraph User["👤 Kullanıcı Verileri"]
        V6[Risk Toleransı<br/>0-100]
        V7[Portföy Exposure<br/>0-100]
    end
    
    Market --> E[("Bulanık<br/>Motor")]
    User --> E
```

## 3. RSI Bölgeleri

```mermaid
graph LR
    subgraph RSI_Zones["RSI Bölgeleri"]
        Z1["0-30<br/>🟢 Aşırı Satım<br/>Alım Fırsatı"]
        Z2["30-45<br/>📉 Düşük"]
        Z3["45-55<br/>⚖️ Normal"]
        Z4["55-70<br/>📈 Yüksek"]
        Z5["70-100<br/>🔴 Aşırı Alım<br/>Satış Sinyali"]
    end
    
    Z1 --> Z2 --> Z3 --> Z4 --> Z5
```

## 4. Panik Faktörleri

```mermaid
flowchart TB
    subgraph Factors["Panik Faktörleri"]
        F1["Hacim Sıçraması<br/>%25 ağırlık"]
        F2["Fiyat Düşüşü<br/>%25 ağırlık"]
        F3["Volatilite<br/>%20 ağırlık"]
        F4["RSI Aşırı Değer<br/>%15 ağırlık"]
        F5["Fear Index<br/>%15 ağırlık"]
    end
    
    Factors --> P["Kapsamlı Panik<br/>Seviyesi"]
    
    P --> |"0-20"| L1["✅ Yok"]
    P --> |"20-40"| L2["😌 Düşük"]
    P --> |"40-60"| L3["😐 Orta"]
    P --> |"60-80"| L4["😰 Yüksek"]
    P --> |"80-100"| L5["🚨 Ekstrem"]
```

## 5. 4 Çıkış Değişkeni

```mermaid
graph LR
    E[("Bulanık<br/>Motor")]
    
    E --> O1["🎯 Karar<br/>0-100"]
    E --> O2["⚠️ Risk<br/>0-100"]
    E --> O3["📐 Pozisyon<br/>0-100"]
    E --> O4["💡 Güven<br/>0-100"]
```

## 6. Karar Skalası

```mermaid
graph LR
    subgraph Decision["Karar Skalası"]
        D1["0-20<br/>🔴 GÜÇLÜ SAT"]
        D2["20-40<br/>🟠 SAT"]
        D3["40-60<br/>🟡 GÖZLEMLE"]
        D4["60-80<br/>🟢 AL"]
        D5["80-100<br/>💚 GÜÇLÜ AL"]
    end
    
    D1 --> D2 --> D3 --> D4 --> D5
```

## 7. Kural Kategorileri

```mermaid
pie title "Kural Kategorileri"
    "Trend Takip" : 12
    "Kontrarian" : 10
    "Risk Yönetimi" : 12
    "Kişiselleştirilmiş" : 8
    "Panik & Fırsat" : 9
    "Pozisyon Boyutlandırma" : 8
```

## 8. Trend Takip Kuralları

```mermaid
flowchart LR
    subgraph Inputs
        T1[Trend = Güçlü Yükseliş]
        T2[RSI = Normal/Düşük]
        T3[Momentum = Pozitif]
    end
    
    subgraph Rules
        R["IF trend=güçlü_yükseliş<br/>AND rsi != aşırı_alım<br/>THEN decision=al"]
    end
    
    subgraph Outputs
        O[Karar: AL]
    end
    
    Inputs --> Rules --> Outputs
```

## 9. Kontrarian Kurallar

```mermaid
flowchart TB
    subgraph Oversold["Aşırı Satım Senaryosu"]
        I1["RSI < 30"]
        I2["Panic > 70"]
        I3["Fear Index < 25"]
        
        R1["Potansiyel Dip<br/>Alım Fırsatı"]
    end
    
    subgraph Overbought["Aşırı Alım Senaryosu"]
        I4["RSI > 70"]
        I5["Sentiment > 0.7"]
        I6["Trend = Extended"]
        
        R2["Potansiyel Tepe<br/>Satış Sinyali"]
    end
    
    I1 & I2 & I3 --> R1
    I4 & I5 & I6 --> R2
```

## 10. Risk Yönetimi Kuralları

```mermaid
flowchart LR
    subgraph HighRisk["Yüksek Risk Durumları"]
        H1["Volatilite > 70"]
        H2["Panic > 80"]
        H3["Exposure > 80"]
    end
    
    subgraph Actions["Risk Azaltma"]
        A1["Pozisyon Küçült"]
        A2["Stop-Loss Sıkılaştır"]
        A3["Yeni İşlem Yapma"]
    end
    
    HighRisk --> Actions
```

## 11. Kişiselleştirilmiş Kurallar

```mermaid
flowchart TB
    subgraph Profiles["Kullanıcı Profilleri"]
        P1["🛡️ Konservatif<br/>Risk Toleransı < 35"]
        P2["⚖️ Dengeli<br/>Risk Toleransı 35-65"]
        P3["🎯 Agresif<br/>Risk Toleransı > 65"]
    end
    
    subgraph Adjustments["Kararlar"]
        A1["Küçük Pozisyon<br/>Yüksek Güven Gerekli"]
        A2["Standart Pozisyon<br/>Normal Parametreler"]
        A3["Büyük Pozisyon<br/>Düşük Güven Kabul"]
    end
    
    P1 --> A1
    P2 --> A2
    P3 --> A3
```

## 12. Panik & Fırsat Kuralları

```mermaid
stateDiagram-v2
    [*] --> Normal: Panic < 40
    Normal --> Warning: Panic 40-60
    Warning --> HighPanic: Panic 60-80
    HighPanic --> Capitulation: Panic > 80
    
    Capitulation --> BuyOpportunity: RSI < 30
    HighPanic --> ReduceRisk: Trend = Düşüş
    Warning --> Monitor: Volatilite Yüksek
```

## 13. Pozisyon Boyutlandırma

```mermaid
flowchart TB
    subgraph Factors["Pozisyon Faktörleri"]
        F1["Güven Seviyesi"]
        F2["Risk Skoru"]
        F3["Portföy Durumu"]
        F4["Volatilite"]
    end
    
    subgraph Sizing["Boyutlandırma"]
        S1["Yüksek Güven<br/>+ Düşük Risk<br/>= Büyük Pozisyon"]
        S2["Düşük Güven<br/>+ Yüksek Risk<br/>= Küçük Pozisyon"]
    end
    
    Factors --> Sizing
```

## 14. Fuzzification Süreci

```mermaid
flowchart LR
    subgraph Input["Crisp Giriş"]
        I["RSI = 28"]
    end
    
    subgraph Fuzz["Üyelik Hesaplama"]
        F1["μ(aşırı_satım) = 0.8"]
        F2["μ(düşük) = 0.4"]
        F3["μ(normal) = 0.0"]
    end
    
    Input --> Fuzz
```

## 15. Defuzzification

```mermaid
flowchart TB
    subgraph Defuzz["Centroid Hesaplama"]
        A["Birleşik Üyelik Fonksiyonu"]
        B["Ağırlık Merkezi Hesapla"]
        C["Crisp Çıkış: 72.5"]
    end
    
    A --> B --> C
```

## 16. XAI Açıklayıcı

```mermaid
flowchart TB
    subgraph Result["Motor Çıkışı"]
        R1["decision=AL"]
        R2["risk=DÜŞÜK"]
        R3["confidence=YÜKSEK"]
    end
    
    subgraph Explainer["XAI Açıklayıcı"]
        E1["Faktör Analizi"]
        E2["Kural Aktivasyonu"]
        E3["Doğal Dil Üretimi"]
    end
    
    subgraph Output["Açıklama"]
        O["🎯 KARAR: AL<br/>RSI aşırı satımda (28)<br/>Trend pozitif (+45)<br/>Güven yüksek<br/>Öneri: %5 pozisyon aç"]
    end
    
    Result --> Explainer --> Output
```

## 17. Dashboard Görselleştirme

```mermaid
graph TB
    subgraph Dashboard["Dashboard Görselleştirme"]
        V1["📊 RSI Üyelik Grafikleri"]
        V2["📈 Volatilite Dağılımı"]
        V3["📉 Trend Göstergesi"]
        V4["🎯 Karar Skoru Barı"]
    end
    
    subgraph Details["Detay Paneli"]
        D1["Aktif Kurallar Listesi"]
        D2["Üyelik Dereceleri"]
        D3["XAI Açıklaması"]
    end
    
    Dashboard --> Details
```

---

# 🔌 ENTEGRASYON DİYAGRAMLARI

## 1. Genel Entegrasyon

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
```

## 2. CoinGecko API Entegrasyonu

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

## 3. Rate Limiting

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

## 4. Fear & Greed Index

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

## 5. Sentiment Dönüşümü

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

## 6. DB Bağlantı Yönetimi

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

## 7. VADER Lexicon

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

## 8. Sentiment Analiz Akışı

```mermaid
flowchart TB
    T["Ham Metin"]
    P["Ön İşleme<br/>(lowercase, clean)"]
    L["Kripto Lexicon<br/>Uygula"]
    V["VADER Analizi"]
    S["Skor<br/>-1 to +1"]
    
    T --> P --> L --> V --> S
```

## 9. scikit-fuzzy Bileşenleri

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

## 10. Streamlit Dashboard Yapısı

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

## 11. Hata Yönetimi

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

---

# 📚 API REFERANS DİYAGRAMLARI

## 1. Fuzzy Modül Sınıfları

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

## 2. Data Modülü Akışı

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

## 3. User Modülü Sınıfları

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

---

# 🚀 DEPLOYMENT DİYAGRAMLARI

## 1. Ağ Gereksinimleri

```mermaid
flowchart LR
    subgraph Server["Sunucu"]
        APP[Uygulama]
    end
    
    subgraph Outbound["Giden Bağlantılar"]
        CG["api.coingecko.com<br/>:443"]
        AM["api.alternative.me<br/>:443"]
    end
    
    subgraph Inbound["Gelen Bağlantılar"]
        WEB["Web Arayüzü<br/>:8501"]
    end
    
    APP --> CG
    APP --> AM
    WEB --> APP
```

## 2. Kurulum Adımları

```mermaid
flowchart TB
    A["1. Kodu İndir"] --> B["2. Sanal Ortam"]
    B --> C["3. Bağımlılıklar"]
    C --> D["4. Yapılandırma"]
    D --> E["5. Test"]
    E --> F["6. Production Run"]
```

## 3. Docker Deployment Mimarisi

```mermaid
flowchart TB
    subgraph Internet
        USER[Kullanıcı]
    end
    
    subgraph Server["Production Sunucu"]
        subgraph Docker["Docker"]
            NGINX[Nginx<br/>:80/:443]
            APP[Fuzzy Trading<br/>:8501]
        end
        
        subgraph Storage["Kalıcı Depolama"]
            VOL_DATA[(data/)]
            VOL_LOGS[(logs/)]
        end
    end
    
    subgraph External["Harici API'lar"]
        CG[CoinGecko]
        AM[Alternative.me]
    end
    
    USER --> |HTTPS| NGINX
    NGINX --> |Proxy| APP
    APP --> VOL_DATA
    APP --> VOL_LOGS
    APP --> CG
    APP --> AM
```

## 4. Güvenlik Katmanları

```mermaid
graph TB
    subgraph Security["Güvenlik Katmanları"]
        S1["🔐 HTTPS/TLS"]
        S2["🛡️ Rate Limiting"]
        S3["🔑 Input Validation"]
        S4["📝 Logging"]
        S5["🚫 CORS Policy"]
    end
```

## 5. Sağlık Kontrolü

```mermaid
sequenceDiagram
    participant Monitor
    participant App
    participant CG as CoinGecko
    participant DB as SQLite
    
    loop Her 30 saniye
        Monitor->>App: GET /_stcore/health
        App->>CG: Bağlantı testi
        CG-->>App: OK
        App->>DB: Bağlantı testi
        DB-->>App: OK
        App-->>Monitor: 200 OK
    end
```

## 6. Önbellek Stratejisi

```mermaid
flowchart LR
    subgraph Cache["Önbellek Katmanları"]
        C1["Session State<br/>(Streamlit)"]
        C2["API Cache<br/>(1 dakika)"]
        C3["Risk Profile<br/>(1 saat)"]
    end
    
    REQ[İstek] --> C1
    C1 --> |Miss| C2
    C2 --> |Miss| API[API Çağrısı]
```

## 7. Sorun Giderme

```mermaid
flowchart TB
    P1["API Timeout"]
    P2["Rate Limit"]
    P3["DB Lock"]
    P4["Memory Leak"]
    
    S1["Timeout artır"]
    S2["Bekleme süresi artır"]
    S3["WAL mode aktifle"]
    S4["Container restart"]
    
    P1 --> S1
    P2 --> S2
    P3 --> S3
    P4 --> S4
```

---

# 📊 ÖZET

| Kaynak | Diyagram Sayısı |
|--------|-----------------|
| Genel Sistem | 1 |
| Mimari | 11 |
| Bulanık Mantık | 17 |
| Entegrasyonlar | 11 |
| API Referans | 3 |
| Deployment | 7 |
| **TOPLAM** | **50** |

---

**Versiyon:** 5.0  
**Son Güncelleme:** Aralık 2025

---

# 🎓 SUNUM REHBERİ: BULANIK MANTIK VE PROJE DETAYLARI

---

## 📖 BÖLÜM 1: BULANIK MANTIK NEDİR?

### 1.1 Tanım

**Bulanık Mantık (Fuzzy Logic)**, 1965 yılında Lotfi Zadeh tarafından geliştirilen, klasik iki değerli mantığın (doğru/yanlış) ötesinde **kısmi doğruluk değerleri** ile çalışan bir matematiksel sistemdir.

### 1.2 Temel Fark

| Klasik Mantık | Bulanık Mantık |
|---------------|----------------|
| Bir eleman ya kümeye aittir ya değildir | Bir eleman kümeye **kısmen** ait olabilir |
| Üyelik: 0 veya 1 | Üyelik: 0 ile 1 arası herhangi bir değer |
| "Sıcak mı?" → Evet/Hayır | "Ne kadar sıcak?" → %70 sıcak |
| Kesin sınırlar | Yumuşak geçişler |
| Bilgisayar düşüncesi | İnsan düşüncesi |

### 1.3 Günlük Hayattan Örnek

**Soru: "Bu kişi uzun mu?"**

**Klasik Mantık:**
```
Eğer boy >= 180cm → UZUN
Eğer boy < 180cm → UZUN DEĞİL

179cm = UZUN DEĞİL
180cm = UZUN
(1 cm farkla tamamen farklı kategori!)
```

**Bulanık Mantık:**
```
179cm = %95 UZUN, %5 ORTA
180cm = %100 UZUN
175cm = %70 UZUN, %30 ORTA
170cm = %40 UZUN, %60 ORTA
```

Bu yaklaşım insan düşüncesine çok daha yakındır.

### 1.4 Neden Bulanık Mantık?

1. **Belirsizlik ile Başa Çıkma**: Gerçek dünya kesin değildir
2. **Dilsel İfadeler**: "biraz", "çok", "oldukça" gibi ifadeleri modelleyebilir
3. **Uzman Bilgisi**: İnsan uzmanların deneyimini kodlayabilir
4. **Basitlik**: Karmaşık matematiksel modellere gerek yok
5. **Açıklanabilirlik**: Kararlar anlaşılabilir kurallarla ifade edilir

---

## 📖 BÖLÜM 2: BULANIK MANTIK NASIL ÇALIŞIR?

### 2.1 Temel Kavramlar

#### Üyelik Fonksiyonu (Membership Function)
Bir değerin bir bulanık kümeye ne kadar ait olduğunu gösteren fonksiyon.

**Örnek - RSI için "Düşük" kategorisi:**
```
RSI = 20 → μ(düşük) = 1.0  (tam üye)
RSI = 35 → μ(düşük) = 0.5  (yarı üye)
RSI = 50 → μ(düşük) = 0.0  (üye değil)
```

#### Dilsel Değişken (Linguistic Variable)
Sayısal değerler yerine kelimelerle ifade edilen değişken.

**Örnek:** RSI değişkeni için dilsel değerler:
- Aşırı Satım (0-30)
- Düşük (25-45)
- Normal (40-60)
- Yüksek (55-75)
- Aşırı Alım (70-100)

### 2.2 Bulanık Çıkarım Süreci (5 Adım)

#### Adım 1: Bulanıklaştırma (Fuzzification)
Gerçek sayıları üyelik derecelerine dönüştürme.

```
GİRİŞ: RSI = 28

ÇIKIŞ:
- μ(aşırı_satım) = 0.8
- μ(düşük) = 0.4
- μ(normal) = 0.0
- μ(yüksek) = 0.0
- μ(aşırı_alım) = 0.0
```

#### Adım 2: Kural Değerlendirme (Rule Evaluation)
IF-THEN kurallarını çalıştırma.

```
KURAL: IF RSI=aşırı_satım AND sentiment=pozitif THEN karar=al

Aktivasyon = MIN(μ(RSI=aşırı_satım), μ(sentiment=pozitif))
           = MIN(0.8, 0.6)
           = 0.6
```

#### Adım 3: Birleştirme (Aggregation)
Tüm kuralların çıkışlarını birleştirme (MAX operatörü).

#### Adım 4: Durullaştırma (Defuzzification)
Bulanık sonucu sayısal değere dönüştürme.

**Centroid Yöntemi:**
```
çıkış = Σ(μ(x) * x) / Σ(μ(x))
```

#### Adım 5: Sonuç Üretme
Sayısal skoru dilsel kategoriye dönüştürme.

```
Skor = 72.5 → Karar = "AL" (60-80 arası)
```

---

## 📖 BÖLÜM 3: BU PROJEDE BULANIK MANTIK NASIL KULLANILIYOR?

### 3.1 Problem Tanımı

**Kripto para yatırımcısının karşılaştığı zorluklar:**
- Piyasa çok volatil ve öngörülmesi zor
- Birçok gösterge var, hangisine güvenmeli?
- Duygular karar vermeyi etkiliyor
- Her yatırımcının risk toleransı farklı
- "Ne zaman almalı, ne zaman satmalı?"

### 3.2 Çözüm: Bulanık Mantık Karar Destek Sistemi

Bu proje, kripto yatırımcılara **AL/SAT/BEKLE** kararlarında yardımcı olan yapay zeka destekli bir sistemdir.

### 3.3 Sistemin Girdileri (7 Adet)

| # | Değişken | Aralık | Kaynak | Açıklama |
|---|----------|--------|--------|----------|
| 1 | **RSI** | 0-100 | Hesaplanan | Aşırı alım/satım göstergesi |
| 2 | **Volatilite** | 0-100 | Hesaplanan | Fiyat dalgalanma şiddeti |
| 3 | **Trend** | -100~+100 | Hesaplanan | EMA crossover ile trend yönü |
| 4 | **Panik** | 0-100 | Hesaplanan | 5 faktörlü panik endeksi |
| 5 | **Duygu** | -1~+1 | API + Kullanıcı | Fear & Greed + kullanıcı hissi |
| 6 | **Risk Toleransı** | 0-100 | Kullanıcı | Konservatif/Agresif profil |
| 7 | **Portföy Durumu** | 0-100 | Kullanıcı | Mevcut kripto pozisyonu |

### 3.4 Sistemin Çıktıları (4 Adet)

| # | Çıktı | Değerler | Anlamı |
|---|-------|----------|--------|
| 1 | **Karar** | GÜÇLÜ SAT / SAT / GÖZLEMLE / AL / GÜÇLÜ AL | Ana tavsiye |
| 2 | **Risk** | Çok Düşük ~ Çok Yüksek | İşlemin risk seviyesi |
| 3 | **Pozisyon** | %0 ~ %10 | Sermayenin ne kadarını yatırmalı |
| 4 | **Güven** | %0 ~ %100 | Sistemin kararına güveni |

### 3.5 Kural Tabanı (67 Kural)

Sistem 6 kategoride toplam 67 IF-THEN kuralı içerir:

| Kategori | Sayı | Örnek |
|----------|------|-------|
| **Trend Takip** | 12 | IF trend=yükseliş AND RSI=normal THEN karar=al |
| **Kontrarian** | 10 | IF RSI=aşırı_satım AND panik=ekstrem THEN karar=güçlü_al |
| **Risk Yönetimi** | 12 | IF volatilite=çok_yüksek THEN risk=çok_yüksek |
| **Kişiselleştirilmiş** | 10 | IF user=konservatif AND risk=yüksek THEN pozisyon=küçük |
| **Panik/Fırsat** | 15 | IF panik=kapitülasyon AND RSI=düşük THEN karar=al |
| **Kullanıcı Öncelikli** | 8 | Kullanıcı tercihlerine ağırlık veren kurallar |

---

## 📖 BÖLÜM 4: PROJE MİMARİSİ

### 4.1 Katmanlı Mimari

```
┌─────────────────────────────────────────────────────────┐
│                   SUNUM KATMANI                          │
│   Streamlit Dashboard  |  CLI (Command Line Interface)  │
├─────────────────────────────────────────────────────────┤
│                    İŞ KATMANI                            │
│   Variables | Rules | Engine | Explainer (XAI)          │
├─────────────────────────────────────────────────────────┤
│                   VERİ KATMANI                           │
│   CryptoAPI | TechnicalIndicators | SentimentAnalyzer   │
├─────────────────────────────────────────────────────────┤
│                 KALICILIK KATMANI                        │
│   SQLite Database | Portfolio | Risk Profile            │
└─────────────────────────────────────────────────────────┘
```

### 4.2 Proje Dosya Yapısı

```
fuzzy/
├── main.py                 # Giriş noktası
├── requirements.txt        # Bağımlılıklar
├── src/
│   ├── fuzzy/              # 🧠 Bulanık mantık modülü
│   │   ├── engine.py       # Ana motor (~400 satır)
│   │   ├── variables.py    # Değişken tanımları (~300 satır)
│   │   ├── rules.py        # 67 kural (~500 satır)
│   │   └── explainer.py    # XAI açıklayıcı (~250 satır)
│   ├── data/               # 📊 Veri modülü
│   │   ├── crypto_api.py   # CoinGecko entegrasyonu (~550 satır)
│   │   ├── indicators.py   # Teknik göstergeler (~700 satır)
│   │   └── sentiment.py    # Duygu analizi (~380 satır)
│   ├── ui/                 # 🖥️ Arayüz modülü
│   │   └── dashboard.py    # Streamlit dashboard (~1400 satır)
│   └── user/               # 👤 Kullanıcı modülü
│       ├── database.py     # SQLite yönetimi
│       ├── portfolio.py    # Portfoöy yönetimi
│       └── risk_profile.py # Risk profili
├── tests/                  # ✅ 73 test
└── docs/                   # 📚 Dokümantasyon
```

### 4.3 Kullanılan Teknolojiler

| Teknoloji | Versiyon | Kullanım |
|-----------|----------|----------|
| Python | 3.10+ | Ana programlama dili |
| scikit-fuzzy | 0.4.2 | Bulanık mantık kütüphanesi |
| Streamlit | 1.28+ | Web arayüzü framework'ü |
| Plotly | 5.0+ | İnteraktif grafikler |
| Pandas | 2.0+ | Veri işleme |
| NumPy | 1.24+ | Sayısal hesaplamalar |
| Requests | 2.31+ | API çağrıları |
| SQLite3 | Standart | Veritabanı |

### 4.4 Harici API'lar

| API | Amaç | Veri |
|-----|------|------|
| **CoinGecko** | Kripto verileri | Fiyat, hacim, piyasa değeri, OHLC |
| **Alternative.me** | Piyasa duygusu | Fear & Greed Index (0-100) |

---

## 📖 BÖLÜM 5: ÖRNEK SENARYO

### 5.1 Girdiler

```
📊 PİYASA VERİLERİ:
- RSI: 28 (aşırı satım bölgesi)
- Volatilite: 18% (düşük)
- Trend: +35 (pozitif)
- Panik: 22% (düşük)
- Fear & Greed: 25 (korku)

👤 KULLANICI GİRDİLERİ:
- Risk Toleransı: 70/100 (agresif)
- Portföy Durumu: 25% (düşük pozisyon)
- Piyasa Hissi: +0.3 (biraz iyimser)
```

### 5.2 Bulanıklaştırma

```
RSI = 28 →
  - aşırı_satım: 0.85
  - düşük: 0.35
  - normal: 0.0

Volatilite = 18 →
  - çok_düşük: 0.4
  - düşük: 0.8
  - orta: 0.0

Trend = 35 →
  - yükseliş: 0.75
  - yatay: 0.25
```

### 5.3 Aktif Kurallar

```
KURAL 5: IF RSI=aşırı_satım AND trend=yükseliş 
         THEN karar=güçlü_al
         Aktivasyon: MIN(0.85, 0.75) = 0.75

KURAL 12: IF volatilite=düşük AND panik=düşük 
          THEN risk=çok_düşük
          Aktivasyon: MIN(0.8, 0.78) = 0.78

KURAL 38: IF user=agresif AND RSI=aşırı_satım 
          THEN pozisyon=büyük
          Aktivasyon: MIN(0.7, 0.85) = 0.7
```

### 5.4 Çıktılar

```
🎯 KARAR: AL (Skor: 74.5/100)
⚠️ RİSK: DÜŞÜK (Skor: 28/100)
📐 POZİSYON: ORTA-BÜYÜK (%5.8 sermaye)
💡 GÜVEN: YÜKSEK (Skor: 78/100)
```

### 5.5 XAI Açıklaması

```
📋 KARAR ANALİZİ
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

🟢 Sistem AL sinyali veriyor.

📊 ANAHTAR FAKTÖRLER:
• RSI 28 ile aşırı satım bölgesinde - güçlü alım fırsatı
• Volatilite %18 ile düşük - güvenli ortam
• Trend +35 ile pozitif - yükseliş desteği var
• Korku endeksi 25 - piyasada korku var, fırsat olabilir

👤 KİŞİSEL FAKTÖRLER:
• Agresif risk profiliniz büyük pozisyon almayı destekliyor
• Portföyünüzün sadece %25'i kripto - daha fazla alabilirsiniz

✨ ÖNERİ:
Koşullar uygun! Sermayenizin %5.8'i kadar pozisyon açabilirsiniz.
```

---

## 📖 BÖLÜM 6: SİSTEMİN AVANTAJLARI

### 6.1 Teknik Avantajlar

| Özellik | Açıklama |
|---------|----------|
| **Belirsizlik Yönetimi** | Piyasa belirsizliğiyle başa çıkabilir |
| **Kişiselleştirme** | Her kullanıcıya özel kararlar |
| **Açıklanabilirlik** | Neden bu karar verildiğini söyleyebilir |
| **Esneklik** | Yeni kurallar kolayca eklenebilir |
| **Gerçek Zamanlı** | Canlı piyasa verileriyle çalışır |

### 6.2 Kullanıcı Avantajları

- ✅ Duygusal kararlardan kaçınma
- ✅ Birden fazla göstergeyi aynı anda değerlendirme
- ✅ Kişisel risk profiline uygun tavsiyeler
- ✅ Anlaşılır açıklamalar
- ✅ Web arayüzü ile kolay kullanım

### 6.3 Kısıtlamalar

- ⚠️ Geçmiş performans gelecek garantisi değildir
- ⚠️ Sistem %100 doğru olamaz
- ⚠️ Piyasa manipülasyonlarını algılayamaz
- ⚠️ Yatırım tavsiyesi değil, karar destek aracıdır

---

## 📖 BÖLÜM 7: SUNUM AKIŞI ÖNERİSİ

### Önerilen 20 Dakikalık Sunum

| Süre | Bölüm | İçerik |
|------|-------|--------|
| 2 dk | Giriş | Problem tanımı: Kripto kararları neden zor? |
| 4 dk | Teori | Bulanık mantık nedir? Klasik mantıktan farkı |
| 3 dk | Örnek | Günlük hayattan bulanık mantık örneği |
| 4 dk | Sistem | 7 giriş, 67 kural, 4 çıkış açıklaması |
| 4 dk | Demo | Canlı dashboard gösterimi |
| 2 dk | Sonuç | Avantajlar, kısıtlamalar, gelecek planlar |
| 1 dk | Kapanış | Sorular |

### Demo İçin Önerilen Senaryolar

1. **Alım Sinyali**: RSI=25, Trend=+40, Volatilite=15
2. **Satım Sinyali**: RSI=75, Trend=-30, Panik=70
3. **Bekle Sinyali**: RSI=50, Trend=0, Volatilite=50

---

## 📖 BÖLÜM 8: SIKÇA SORULAN SORULAR

**S: Neden makine öğrenmesi yerine bulanık mantık kullandınız?**
C: Bulanık mantık açıklanabilir ve yorumlanabilir. Makine öğrenmesi kara kutu gibidir, bulanık mantıkta her karar açıklanabilir.

**S: Sistem gerçekten çalışıyor mu?**
C: Sistem gerçek zamanlı veri kullanır ve mantıksal kurallarla karar verir. Ancak hiçbir sistem %100 doğru olamaz.

**S: 67 kural yeterli mi?**
C: Bu kurallar uzman bilgisine dayanır ve genişletilebilir. Sistem modüler tasarlanmıştır.

**S: Hangi coinleri destekliyor?**
C: CoinGecko'da listelenen tüm coinleri destekler: Bitcoin, Ethereum, Solana, vb.

---

## 📊 ÖZET TABLO

| Özellik | Değer |
|---------|-------|
| **Proje Adı** | Bulanık Mantık Kripto Al/Sat Karar Destek Sistemi |
| **Giriş Değişkenleri** | 7 |
| **Çıkış Değişkenleri** | 4 |
| **Toplam Kural** | 67 |
| **Kural Kategorisi** | 6 |
| **Toplam Kod Satırı** | ~5000 |
| **Test Sayısı** | 73 |
| **API Entegrasyonu** | 2 (CoinGecko, Alternative.me) |
| **Arayüz** | Web (Streamlit) + CLI |

---

**© 2025 - Bulanık Mantık Kripto Projesi**
