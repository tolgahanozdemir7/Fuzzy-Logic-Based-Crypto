# 🧠 Bulanık Mantık Sistemi

> 7 giriş değişkeni, 4 çıkış değişkeni ve 59 IF-THEN kuralı ile kapsamlı bulanık çıkarım sistemi

---

## 📋 İçindekiler

- [Bulanık Mantık Teorisi](#-bulanık-mantık-teorisi)
- [Giriş Değişkenleri](#-giriş-değişkenleri)
- [Çıkış Değişkenleri](#-çıkış-değişkenleri)
- [Kural Tabanı](#-kural-tabanı)
- [Çıkarım Süreci](#-çıkarım-süreci)
- [XAI Açıklayıcı](#-xai-açıklayıcı)

---

## 📖 Bulanık Mantık Teorisi

Bulanık mantık, klasik mantığın "doğru/yanlış" ikili yapısının ötesinde, **kısmi üyelik** kavramını kullanır. Bir değer aynı anda birden fazla kümeye farklı derecelerle ait olabilir.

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

### Temel Kavramlar

| Kavram | Tanım |
|--------|-------|
| **Üyelik Fonksiyonu** | Bir değerin bir kümeye ait olma derecesini tanımlar (0-1) |
| **Fuzzification** | Crisp değerleri üyelik derecelerine dönüştürme |
| **Inference** | Kuralları değerlendirme ve sonuç üretme |
| **Defuzzification** | Bulanık çıkışı crisp değere dönüştürme |

---

## 📥 Giriş Değişkenleri

Sistem **7 giriş değişkeni** kullanır:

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

### 1. Volatilite (volatility)
**Aralık:** 0-100 | **Birim:** Yüzde

Piyasa oynaklığını ölçer. Yüksek volatilite = yüksek risk.

```mermaid
xychart-beta
    title "Volatilite Üyelik Fonksiyonları"
    x-axis "Volatilite (%)" 0 --> 100
    y-axis "Üyelik Derecesi" 0 --> 1
    line "Çok Düşük" [1, 1, 0.5, 0, 0, 0, 0, 0, 0, 0, 0]
    line "Düşük" [0, 0, 0.5, 1, 0.5, 0, 0, 0, 0, 0, 0]
    line "Orta" [0, 0, 0, 0, 0.5, 1, 0.5, 0, 0, 0, 0]
    line "Yüksek" [0, 0, 0, 0, 0, 0, 0.5, 1, 0.5, 0, 0]
    line "Çok Yüksek" [0, 0, 0, 0, 0, 0, 0, 0, 0.5, 1, 1]
```

| Dilsel Değer | Aralık | Fonksiyon Tipi |
|--------------|--------|----------------|
| çok_düşük | 0-20 | Trapez (0, 0, 5, 20) |
| düşük | 10-40 | Trapez (10, 20, 30, 40) |
| orta | 30-60 | Trapez (30, 40, 50, 60) |
| yüksek | 50-80 | Trapez (50, 60, 70, 80) |
| çok_yüksek | 70-100 | Trapez (70, 85, 100, 100) |

### 2. RSI (Relative Strength Index)
**Aralık:** 0-100 | **Birim:** İndeks değeri

Aşırı alım/satım durumunu gösterir.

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

| Dilsel Değer | Aralık | Yorum |
|--------------|--------|-------|
| aşırı_satım | 0-30 | Güçlü alım fırsatı |
| düşük | 25-45 | Potansiyel alım |
| normal | 40-60 | Nötr |
| yüksek | 55-75 | Dikkatli ol |
| aşırı_alım | 70-100 | Güçlü satış sinyali |

### 3. Duygu (sentiment)
**Aralık:** -1 to +1 | **Kaynak:** Fear & Greed Index

Piyasa duygusunu ölçer.

| Dilsel Değer | Aralık | Açıklama |
|--------------|--------|----------|
| çok_negatif | -1 to -0.5 | Ekstrem korku |
| negatif | -0.6 to -0.1 | Olumsuz haberler |
| nötr | -0.2 to +0.2 | Belirsizlik |
| pozitif | +0.1 to +0.6 | Olumlu haberler |
| çok_pozitif | +0.5 to +1 | Ekstrem açgözlülük |

### 4. Panik (panic)
**Aralık:** 0-100 | **Kaynak:** 5 faktör bileşimi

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

### 5. Trend
**Aralık:** -100 to +100 | **Hesaplama:** EMA crossover

| Dilsel Değer | Aralık | Yorum |
|--------------|--------|-------|
| güçlü_düşüş | -100 to -50 | Ayı piyasası |
| düşüş | -60 to -10 | Düşüş eğilimi |
| yatay | -20 to +20 | Konsolidasyon |
| yükseliş | +10 to +60 | Yükseliş eğilimi |
| güçlü_yükseliş | +50 to +100 | Boğa piyasası |

### 6. Kullanıcı Risk Toleransı
**Aralık:** 0-100 | **Kaynak:** Kullanıcı profili

| Dilsel Değer | Aralık | Açıklama |
|--------------|--------|----------|
| konservatif | 0-40 | Düşük risk, sermaye koruma |
| dengeli | 30-70 | Orta risk, denge |
| agresif | 60-100 | Yüksek risk, yüksek getiri |

### 7. Portföy Exposure
**Aralık:** 0-100 | **Kaynak:** Portföy durumu

| Dilsel Değer | Aralık | Açıklama |
|--------------|--------|----------|
| boş | 0-15 | Yeni pozisyon fırsatı |
| düşük | 10-35 | Eklenebilir |
| orta | 25-60 | Dengeli |
| yüksek | 50-85 | Dikkatli ol |
| aşırı | 75-100 | Risk azalt |

---

## 📤 Çıkış Değişkenleri

Sistem **4 çıkış değişkeni** üretir:

```mermaid
graph LR
    E[("Bulanık<br/>Motor")]
    
    E --> O1["🎯 Karar<br/>0-100"]
    E --> O2["⚠️ Risk<br/>0-100"]
    E --> O3["📐 Pozisyon<br/>0-100"]
    E --> O4["💡 Güven<br/>0-100"]
```

### 1. Karar (decision)
**Aralık:** 0-100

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

### 2. Risk (risk)
**Aralık:** 0-100

| Dilsel Değer | Aralık | Emoji | Açıklama |
|--------------|--------|-------|----------|
| çok_düşük | 0-20 | 🛡️ | Minimal risk |
| düşük | 20-40 | 😌 | Kabul edilebilir |
| orta | 40-60 | 😐 | Dikkatli ol |
| yüksek | 60-80 | 😰 | Yüksek risk |
| çok_yüksek | 80-100 | 🚨 | Tehlikeli |

### 3. Pozisyon Boyutu (position_size)
**Aralık:** 0-100 → Max %10 sermaye

| Skor | Pozisyon | Yüzde |
|------|----------|-------|
| 0-10 | Sıfır | %0 |
| 10-25 | Çok Küçük | %1-2.5 |
| 25-40 | Küçük | %2.5-4 |
| 40-60 | Orta | %4-6 |
| 60-80 | Büyük | %6-8 |
| 80-100 | Maksimum | %8-10 |

### 4. Güven (confidence)
**Aralık:** 0-100

| Dilsel Değer | Aralık | Anlam |
|--------------|--------|-------|
| çok_düşük | 0-25 | Sinyal zayıf |
| düşük | 25-45 | Ek doğrulama gerekli |
| orta | 45-65 | Makul güven |
| yüksek | 65-85 | Güvenilir sinyal |
| çok_yüksek | 85-100 | Çok güvenilir |

---

## 📋 Kural Tabanı

Sistem **59 IF-THEN kuralı** içerir, 6 kategoride organize edilmiştir:

```mermaid
pie title "Kural Kategorileri"
    "Trend Takip" : 12
    "Kontrarian" : 10
    "Risk Yönetimi" : 12
    "Kişiselleştirilmiş" : 8
    "Panik & Fırsat" : 9
    "Pozisyon Boyutlandırma" : 8
```

### Kategori 1: Trend Takip Kuralları (12 kural)

Trendle aynı yönde işlem önerir.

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

**Örnek Kurallar:**
```
Kural 1:  IF trend=güçlü_yükseliş AND rsi=normal 
          THEN decision=al, risk=düşük, confidence=yüksek

Kural 2:  IF trend=güçlü_yükseliş AND rsi=düşük AND sentiment=pozitif
          THEN decision=güçlü_al, position=büyük

Kural 3:  IF trend=güçlü_düşüş AND rsi=aşırı_alım
          THEN decision=güçlü_sat, risk=yüksek

Kural 4:  IF trend=düşüş AND sentiment=negatif
          THEN decision=sat, confidence=orta
```

### Kategori 2: Kontrarian Kurallar (10 kural)

Trende karşı, aşırı değerlerde tersine işlem önerir.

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

**Örnek Kurallar:**
```
Kural 13: IF rsi=aşırı_satım AND panic=ekstrem AND sentiment=çok_negatif
          THEN decision=güçlü_al, risk=orta, confidence=yüksek
          # Kapitülasyon dip fırsatı

Kural 14: IF rsi=aşırı_satım AND trend=yatay
          THEN decision=al, position=orta

Kural 15: IF rsi=aşırı_alım AND sentiment=çok_pozitif
          THEN decision=sat, risk=yüksek
          # Aşırı iyimserlik uyarısı
```

### Kategori 3: Risk Yönetimi Kuralları (12 kural)

Sermaye koruması ve risk kontrolü için.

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

**Örnek Kurallar:**
```
Kural 23: IF volatility=çok_yüksek AND panic=yüksek
          THEN decision=gözlemle, risk=çok_yüksek, position=sıfır

Kural 24: IF exposure=aşırı AND trend=düşüş
          THEN decision=sat, position=küçük
          # Aşırı pozisyon azaltma

Kural 25: IF volatility=yüksek AND user_risk=konservatif
          THEN decision=gözlemle, position=çok_küçük
```

### Kategori 4: Kişiselleştirilmiş Kurallar (8 kural)

Kullanıcı profiline göre uyarlanmış kararlar.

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

**Örnek Kurallar:**
```
Kural 35: IF user_risk=konservatif AND decision=al
          THEN position=küçük, risk=düşük gerekli

Kural 36: IF user_risk=agresif AND rsi=aşırı_satım AND panic=yüksek
          THEN decision=güçlü_al, position=büyük
          # Agresif kullanıcılar için dip alım

Kural 37: IF user_risk=dengeli AND uncertainty=yüksek
          THEN decision=gözlemle
```

### Kategori 5: Panik & Fırsat Kuralları (9 kural)

Piyasa panik durumlarında fırsat tespiti.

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

**Örnek Kurallar:**
```
Kural 44: IF panic=ekstrem AND rsi=aşırı_satım AND trend=yatay
          THEN decision=güçlü_al, confidence=yüksek
          # Kapitülasyon dip alma

Kural 45: IF panic=yüksek AND exposure=yüksek
          THEN decision=sat, position=küçük
          # Panik sırasında pozisyon azalt

Kural 46: IF panic=düşük AND trend=güçlü_yükseliş
          THEN decision=al, confidence=yüksek
```

### Kategori 6: Pozisyon Boyutlandırma Kuralları (8 kural)

Optimal pozisyon boyutunu belirler.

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

**Örnek Kurallar:**
```
Kural 52: IF confidence=yüksek AND risk=düşük AND exposure=düşük
          THEN position=büyük

Kural 53: IF confidence=düşük OR risk=yüksek
          THEN position=küçük

Kural 54: IF exposure=aşırı
          THEN position=sıfır
          # Yeni pozisyon açma
```

---

## ⚙️ Çıkarım Süreci

### Adım 1: Bulanıklaştırma (Fuzzification)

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

### Adım 2: Kural Değerlendirme

```python
# Örnek Kural Aktivasyonu
IF rsi=aşırı_satım AND sentiment=pozitif AND panic=düşük
THEN decision=güçlü_al

# Aktivasyon Derecesi (MIN operatörü)
activation = min(0.8, 0.6, 0.7) = 0.6
```

### Adım 3: Birleştirme (Aggregation)

Tüm aktif kuralların çıkışları MAX operatörü ile birleştirilir.

### Adım 4: Durullaştırma (Defuzzification)

**Centroid (Ağırlık Merkezi) Yöntemi:**

$$decision = \frac{\sum_{x} \mu(x) \cdot x}{\sum_{x} \mu(x)}$$

```mermaid
flowchart TB
    subgraph Defuzz["Centroid Hesaplama"]
        A["Birleşik Üyelik Fonksiyonu"]
        B["Ağırlık Merkezi Hesapla"]
        C["Crisp Çıkış: 72.5"]
    end
    
    A --> B --> C
```

---

## 🔍 XAI Açıklayıcı

Sistem, her kararı **doğal dil açıklamalarıyla** destekler.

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

### Örnek Açıklama Raporu

```
🎯 KARAR ANALİZİ
==================================================

🟢 Sistem AL sinyali veriyor. Çoğu koşul olumlu.

En etkili faktör: RSI (📈 Alım fırsatı - aşırı satım)

📊 ANAHTAR FAKTÖRLER
------------------------------
• RSI: 28 → 📈 Alım fırsatı (aşırı satım)
• Trend: +45 → 📈 Güçlü yükseliş desteği
• Volatilite: 25% → ✅ Düşük risk ortamı
• Panic: 15% → ✅ Sakin piyasa

🔒 RİSK DEĞERLENDİRMESİ
------------------------------
✅ Düşük risk

💡 GÜVEN SEVİYESİ
------------------------------
👍 Güvenilir sinyal - çoğu gösterge tutarlı

✨ ÖNERİ
------------------------------
🚀 Koşullar uygun! %5 oranında pozisyon açabilirsiniz.
```

---

## 📊 Üyelik Fonksiyonu Görselleştirme

Dashboard'da her değişken için interaktif üyelik fonksiyonu grafikleri görüntülenir:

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

## 🔧 Kural Özelleştirme

Geliştiriciler, `rules.py` dosyasında kural ekleyebilir veya düzenleyebilir:

```python
# Yeni kural ekleme örneği
from skfuzzy import control as ctrl

# Kural tanımı
new_rule = ctrl.Rule(
    antecedent=(
        (self.v.rsi['aşırı_satım']) & 
        (self.v.sentiment['pozitif']) &
        (self.v.panic['düşük'])
    ),
    consequent=(
        self.v.decision['güçlü_al'],
        self.v.risk['düşük'],
        self.v.confidence['yüksek']
    )
)

# Kural listesine ekle
self.rules.append(new_rule)
```

---

## 📈 Performans Metrikleri

| Metrik | Değer |
|--------|-------|
| Kural değerlendirme süresi | <50ms |
| Toplam çıkarım süresi | <100ms |
| Bellek kullanımı (motor) | ~50MB |
| Desteklenen paralel değerlendirme | Evet |
