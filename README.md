# 🎯 Bulanık Mantık ile Kripto Al/Sat Karar Destek Sistemi

## 📖 Proje Hakkında

Bu proje, **bulanık mantık (fuzzy logic)** kullanarak kripto para piyasalarında al/sat kararları veren bir karar destek sistemidir. Sistem, teknik analiz göstergeleri ile yatırımcı psikolojisini birleştirerek akıllı kararlar üretir.

### 🎓 Akademik Bilgi
- **Ders**: Bulanık Mantık
- **Dönem**: 2024-2025 Güz
- **Bölüm**: Bilgisayar Mühendisliği - 4. Sınıf

## 🔧 Sistem Mimarisi

```
┌─────────────────────────────────────────────────────────────┐
│                    GİRİŞ DEĞİŞKENLERİ                       │
├─────────────┬─────────────┬─────────────┬───────────────────┤
│ Volatilite  │    RSI      │ Duygu Skoru │  Panik Seviyesi   │
│   (0-100)   │   (0-100)   │  (-1,+1)    │     (0-100)       │
└──────┬──────┴──────┬──────┴──────┬──────┴────────┬──────────┘
       │             │             │               │
       ▼             ▼             ▼               ▼
┌─────────────────────────────────────────────────────────────┐
│              BULANIKLAŞTIRMA (Fuzzification)                │
│         Üyelik fonksiyonları ile bulanık değerlere          │
└─────────────────────────┬───────────────────────────────────┘
                          │
                          ▼
┌─────────────────────────────────────────────────────────────┐
│                    KURAL TABANI                             │
│              ~25-30 IF-THEN kuralı                          │
│  Örn: IF RSI is AŞIRI_SATIM AND Duygu is POZİTİF           │
│       THEN Karar is AL AND Risk is DÜŞÜK                    │
└─────────────────────────┬───────────────────────────────────┘
                          │
                          ▼
┌─────────────────────────────────────────────────────────────┐
│              DURULAŞTIRMA (Defuzzification)                  │
│              Centroid (Ağırlık Merkezi) Yöntemi             │
└─────────────────────────┬───────────────────────────────────┘
                          │
                          ▼
┌─────────────────────────────────────────────────────────────┐
│                    ÇIKIŞ DEĞİŞKENLERİ                        │
├─────────────────────────────┬───────────────────────────────┤
│      Karar (0-100)          │       Risk Skoru (0-100)      │
│ Güçlü Sat|Sat|Gözle|Al|G.Al │   Düşük|Orta|Yüksek|Ç.Yüksek  │
└─────────────────────────────┴───────────────────────────────┘
```

## 🚀 Kurulum

### Gereksinimler
- Python 3.8 veya üzeri
- pip (Python paket yöneticisi)

### Adımlar

```bash
# 1. Sanal ortam oluştur (önerilir)
python -m venv venv

# 2. Sanal ortamı aktive et
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# 3. Bağımlılıkları yükle
pip install -r requirements.txt

# 4. Uygulamayı başlat
streamlit run src/ui/dashboard.py
```

## 📊 Kullanım

### Web Arayüzü
```bash
streamlit run src/ui/dashboard.py
```
Tarayıcınızda `http://localhost:8501` adresine gidin.

### Komut Satırı
```python
from src.fuzzy.engine import AdvancedFuzzyTradingEngine

# Motor oluştur
engine = AdvancedFuzzyTradingEngine()

# Karar al (7 giriş değişkeni)
result = engine.evaluate(
    volatility=35,           # Volatilite %35
    rsi=28,                  # RSI 28 (aşırı satım bölgesi)
    sentiment=0.4,           # Pozitif haber duygusu
    panic_level=20,          # Düşük panik
    trend=45,                # Yükseliş trendi
    user_risk_tolerance=50,  # Dengeli profil
    portfolio_exposure=25    # %25 pozisyon
)

print(f"Karar: {result['decision']}")        # AL
print(f"Karar Skoru: {result['decision_score']:.2f}")  # 72.5
print(f"Risk: {result['risk']}")              # DÜŞÜK
print(f"Risk Skoru: {result['risk_score']:.2f}")      # 25.3
```

## 📁 Proje Yapısı

```
fuzzy/
├── src/
│   ├── fuzzy/              # Bulanık mantık modülleri
│   │   ├── __init__.py
│   │   ├── variables.py    # Giriş/Çıkış değişkenleri
│   │   ├── rules.py        # Kural tabanı
│   │   └── engine.py       # Çıkarım motoru
│   │
│   ├── data/               # Veri işleme modülleri
│   │   ├── __init__.py
│   │   ├── crypto_api.py   # Kripto API entegrasyonu
│   │   ├── indicators.py   # Teknik göstergeler
│   │   └── sentiment.py    # Haber duygu analizi
│   │
│   └── ui/                 # Kullanıcı arayüzü
│       ├── __init__.py
│       └── dashboard.py    # Streamlit dashboard
│
├── tests/                  # Test dosyaları
├── docs/                   # Dökümanlar
├── requirements.txt        # Python bağımlılıkları
├── main.py                 # Ana uygulama
└── README.md               # Bu dosya
```

## 🧪 Testler

```bash
# Tüm testleri çalıştır
pytest tests/ -v

# Sadece bulanık mantık testleri
pytest tests/test_fuzzy_engine.py -v
```

## 📝 Lisans

Bu proje eğitim amaçlı geliştirilmiştir.

## 👤 İletişim

Bilgisayar Mühendisliği - 4. Sınıf Öğrencisi
