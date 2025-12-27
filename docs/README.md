# 🎯 Bulanık Mantık Kripto Al/Sat Karar Destek Sistemi

[![Python 3.8+](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](../LICENSE)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.28+-red.svg)](https://streamlit.io/)

> **Fuzzy Logic Based Crypto Trading Decision Support System**  
> Yapay zeka destekli, açıklanabilir kripto para alım-satım karar sistemi.

---

## 📋 İçindekiler

- [Genel Bakış](#-genel-bakış)
- [Hızlı Başlangıç](#-hızlı-başlangıç)
- [Sistem Gereksinimleri](#-sistem-gereksinimleri)
- [Özellikler](#-özellikler)
- [Dokümantasyon](#-dokümantasyon)
- [Katkıda Bulunma](#-katkıda-bulunma)
- [Lisans](#-lisans)

---

## 🎯 Genel Bakış

Bu proje, bulanık mantık (fuzzy logic) kullanarak kripto para piyasalarında alım-satım kararları üreten akıllı bir karar destek sistemidir.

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

### Temel Özellikler

| Özellik | Açıklama |
|---------|----------|
| **7 Giriş Değişkeni** | RSI, volatilite, trend, duygu, panik, risk toleransı, portföy durumu |
| **4 Çıkış Değişkeni** | Karar (AL/SAT/GÖZLEMLE), risk, pozisyon boyutu, güven |
| **59 Kural** | Trend takip, kontrarian, risk yönetimi, kişiselleştirilmiş kurallar |
| **XAI Desteği** | Açıklanabilir AI ile karar gerekçeleri |
| **Canlı Veri** | CoinGecko ve Fear & Greed Index entegrasyonu |

---

## 🚀 Hızlı Başlangıç

### 1. Klonlama ve Kurulum

```bash
# Projeyi klonla
git clone https://github.com/ludopoly/fuzzy-crypto-trading.git
cd fuzzy-crypto-trading

# Sanal ortam oluştur
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Bağımlılıkları yükle
pip install -r requirements.txt
```

### 2. Web Dashboard'u Başlat

```bash
python main.py run
# veya doğrudan:
streamlit run src/ui/dashboard.py
```

### 3. Komut Satırı Analizi

```bash
# Tek seferlik analiz
python main.py analyze --coin bitcoin --risk 50 --exposure 25

# Demo senaryoları
python main.py demo

# Testleri çalıştır
python main.py test
```

---

## 💻 Sistem Gereksinimleri

| Gereksinim | Minimum | Önerilen |
|------------|---------|----------|
| Python | 3.8+ | 3.10+ |
| RAM | 4 GB | 8 GB |
| Disk | 500 MB | 1 GB |
| İnternet | Gerekli | Gerekli |

### Bağımlılıklar

```
scikit-fuzzy>=0.4.2    # Bulanık mantık
numpy>=1.21.0          # Sayısal hesaplamalar
pandas>=1.3.0          # Veri işleme
streamlit>=1.28.0      # Web dashboard
plotly>=5.0.0          # Grafikler
requests>=2.26.0       # API çağrıları
vaderSentiment>=3.3.2  # Duygu analizi
```

---

## ✨ Özellikler

### Veri Katmanı
- **CoinGecko API**: Fiyat, hacim, piyasa değeri
- **Alternative.me**: Fear & Greed Index
- **Teknik Göstergeler**: RSI, MACD, Bollinger, SMA, EMA

### Bulanık Mantık Motoru
- **7 giriş değişkeni** ile kapsamlı analiz
- **59 IF-THEN kuralı** 6 kategoride
- **Centroid defuzzification** yöntemi

### Kullanıcı Yönetimi
- Kişisel risk profili hesaplama
- Portföy takibi ve PnL analizi
- SQLite veritabanı ile kalıcı depolama

### Dashboard
- Gerçek zamanlı fiyat grafikleri
- Üyelik fonksiyonu görselleştirme
- XAI açıklamaları

---

## 📚 Dokümantasyon

| Doküman | Açıklama |
|---------|----------|
| [ARCHITECTURE.md](ARCHITECTURE.md) | Sistem mimarisi ve veri akışı |
| [API_REFERENCE.md](API_REFERENCE.md) | Kapsamlı API referansı |
| [FUZZY_LOGIC.md](FUZZY_LOGIC.md) | Bulanık mantık detayları |
| [INTEGRATIONS.md](INTEGRATIONS.md) | Harici entegrasyonlar |
| [DEPLOYMENT.md](DEPLOYMENT.md) | Üretim ortamı kurulumu |

---

## 🤝 Katkıda Bulunma

1. Fork yapın
2. Feature branch oluşturun (`git checkout -b feature/amazing-feature`)
3. Commit yapın (`git commit -m 'Add amazing feature'`)
4. Push yapın (`git push origin feature/amazing-feature`)
5. Pull Request açın

---

## 📄 Lisans

MIT License - Detaylar için [LICENSE](../LICENSE) dosyasına bakın.

**© 2025 Ludopoly Team**

---

## ⚠️ Sorumluluk Reddi

> Bu sistem yatırım tavsiyesi vermez. Tüm kararlarınızı kendi araştırmanıza dayandırın. Kripto para piyasaları yüksek risk içerir.
