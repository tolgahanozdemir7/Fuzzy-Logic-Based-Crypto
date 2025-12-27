# 🚀 Deployment Rehberi

> Bulanık Mantık Kripto Al/Sat Sisteminin üretim ortamına kurulumu

---

## 📋 İçindekiler

- [Sistem Gereksinimleri](#-sistem-gereksinimleri)
- [Kurulum Adımları](#-kurulum-adımları)
- [Yapılandırma](#-yapılandırma)
- [Streamlit Deployment](#-streamlit-deployment)
- [Docker Deployment](#-docker-deployment)
- [Güvenlik](#-güvenlik)
- [İzleme ve Loglama](#-izleme-ve-loglama)
- [Performans Optimizasyonu](#-performans-optimizasyonu)
- [Sorun Giderme](#-sorun-giderme)

---

## 💻 Sistem Gereksinimleri

### Minimum Gereksinimler

| Bileşen | Minimum | Önerilen |
|---------|---------|----------|
| **CPU** | 2 çekirdek | 4 çekirdek |
| **RAM** | 4 GB | 8 GB |
| **Disk** | 2 GB | 5 GB |
| **Python** | 3.8 | 3.10+ |
| **OS** | Linux/Windows/macOS | Ubuntu 22.04 LTS |

### Ağ Gereksinimleri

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

| Port | Protokol | Amaç |
|------|----------|------|
| 8501 | TCP | Streamlit Dashboard |
| 443 | TCP (Outbound) | API çağrıları |

---

## 📥 Kurulum Adımları

### 1. Ortam Hazırlığı

```bash
# Sistem güncellemesi (Ubuntu/Debian)
sudo apt update && sudo apt upgrade -y

# Python ve pip kurulumu
sudo apt install python3.10 python3.10-venv python3-pip -y

# Proje dizini oluştur
mkdir -p /opt/fuzzy-trading
cd /opt/fuzzy-trading
```

### 2. Proje Kurulumu

```mermaid
flowchart TB
    A["1. Kodu İndir"] --> B["2. Sanal Ortam"]
    B --> C["3. Bağımlılıklar"]
    C --> D["4. Yapılandırma"]
    D --> E["5. Test"]
    E --> F["6. Production Run"]
```

```bash
# Kodu klonla veya indir
git clone https://github.com/ludopoly/fuzzy-crypto-trading.git .

# Sanal ortam oluştur
python3.10 -m venv venv
source venv/bin/activate

# Bağımlılıkları yükle
pip install --upgrade pip
pip install -r requirements.txt

# VADER veri setini indir
python -c "import nltk; nltk.download('vader_lexicon')"

# Testleri çalıştır
python main.py test
```

### 3. Dizin Yapısı Kontrolü

```
/opt/fuzzy-trading/
├── main.py
├── requirements.txt
├── venv/
├── src/
│   ├── data/
│   ├── fuzzy/
│   ├── ui/
│   └── user/
├── tests/
├── docs/
├── data/            # Oluşturulacak (veritabanı)
└── logs/            # Oluşturulacak (loglar)
```

---

## ⚙️ Yapılandırma

### Ortam Değişkenleri

```bash
# .env dosyası oluştur (opsiyonel)
cat > .env << EOF
# Uygulama Ayarları
FUZZY_ENV=production
FUZZY_DEBUG=false
FUZZY_LOG_LEVEL=INFO

# API Ayarları
COINGECKO_RATE_LIMIT=1.5
API_TIMEOUT=30

# Streamlit Ayarları
STREAMLIT_SERVER_PORT=8501
STREAMLIT_SERVER_ADDRESS=0.0.0.0
STREAMLIT_SERVER_HEADLESS=true

# Veritabanı
DATABASE_PATH=/opt/fuzzy-trading/data/user_data.db
EOF
```

### Streamlit Yapılandırması

```bash
# ~/.streamlit/config.toml
mkdir -p ~/.streamlit

cat > ~/.streamlit/config.toml << EOF
[server]
port = 8501
address = "0.0.0.0"
headless = true
enableCORS = false
enableXsrfProtection = true
maxUploadSize = 10

[browser]
gatherUsageStats = false

[theme]
primaryColor = "#6366f1"
backgroundColor = "#0a0a15"
secondaryBackgroundColor = "#1a1a2e"
textColor = "#ffffff"
font = "sans serif"

[logger]
level = "info"
EOF
```

---

## 🌐 Streamlit Deployment

### Yerel Çalıştırma

```bash
cd /opt/fuzzy-trading
source venv/bin/activate
streamlit run src/ui/dashboard.py
```

### Systemd Service

```bash
# Service dosyası oluştur
sudo cat > /etc/systemd/system/fuzzy-trading.service << EOF
[Unit]
Description=Fuzzy Trading Dashboard
After=network.target

[Service]
Type=simple
User=www-data
Group=www-data
WorkingDirectory=/opt/fuzzy-trading
Environment="PATH=/opt/fuzzy-trading/venv/bin"
ExecStart=/opt/fuzzy-trading/venv/bin/streamlit run src/ui/dashboard.py --server.port 8501 --server.address 0.0.0.0
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
EOF

# Service'i aktifleştir
sudo systemctl daemon-reload
sudo systemctl enable fuzzy-trading
sudo systemctl start fuzzy-trading
sudo systemctl status fuzzy-trading
```

### Nginx Reverse Proxy

```nginx
# /etc/nginx/sites-available/fuzzy-trading
server {
    listen 80;
    server_name your-domain.com;
    
    # HTTPS'e yönlendir
    return 301 https://$server_name$request_uri;
}

server {
    listen 443 ssl http2;
    server_name your-domain.com;
    
    ssl_certificate /etc/letsencrypt/live/your-domain.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/your-domain.com/privkey.pem;
    
    location / {
        proxy_pass http://localhost:8501;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_read_timeout 86400;
    }
    
    # WebSocket desteği için
    location /_stcore/stream {
        proxy_pass http://localhost:8501/_stcore/stream;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
    }
}
```

---

## 🐳 Docker Deployment

### Dockerfile

```dockerfile
# Dockerfile
FROM python:3.10-slim

# Çalışma dizini
WORKDIR /app

# Sistem bağımlılıkları
RUN apt-get update && apt-get install -y \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Python bağımlılıkları
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# VADER veri seti
RUN python -c "import nltk; nltk.download('vader_lexicon')"

# Uygulama kodu
COPY . .

# Veri dizini
RUN mkdir -p /app/data

# Port
EXPOSE 8501

# Sağlık kontrolü
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD curl -f http://localhost:8501/_stcore/health || exit 1

# Başlatma
CMD ["streamlit", "run", "src/ui/dashboard.py", \
     "--server.port=8501", \
     "--server.address=0.0.0.0", \
     "--server.headless=true"]
```

### Docker Compose

```yaml
# docker-compose.yml
version: '3.8'

services:
  fuzzy-trading:
    build: .
    container_name: fuzzy-trading
    ports:
      - "8501:8501"
    volumes:
      - ./data:/app/data
      - ./logs:/app/logs
    environment:
      - FUZZY_ENV=production
      - STREAMLIT_SERVER_PORT=8501
    restart: unless-stopped
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8501/_stcore/health"]
      interval: 30s
      timeout: 10s
      retries: 3
    networks:
      - fuzzy-network

networks:
  fuzzy-network:
    driver: bridge
```

### Docker Komutları

```bash
# Build
docker-compose build

# Başlat
docker-compose up -d

# Logları izle
docker-compose logs -f

# Durdur
docker-compose down
```

### Deployment Mimarisi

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

---

## 🔒 Güvenlik

### Güvenlik Kontrol Listesi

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

- [ ] **HTTPS Aktif**: Let's Encrypt ile SSL sertifikası
- [ ] **Rate Limiting**: API çağrıları sınırlı
- [ ] **Input Validation**: Tüm giriş değerleri doğrulanır
- [ ] **XSRF Protection**: Streamlit XSRF koruması aktif
- [ ] **Güvenli Headers**: Security headers eklendi
- [ ] **Log Sanitization**: Hassas veri loglanmaz

### Nginx Güvenlik Headers

```nginx
# Güvenlik başlıkları ekle
add_header X-Frame-Options "SAMEORIGIN" always;
add_header X-Content-Type-Options "nosniff" always;
add_header X-XSS-Protection "1; mode=block" always;
add_header Referrer-Policy "strict-origin-when-cross-origin" always;
add_header Content-Security-Policy "default-src 'self'; script-src 'self' 'unsafe-inline' 'unsafe-eval'; style-src 'self' 'unsafe-inline';" always;
```

### Firewall Ayarları

```bash
# UFW ile temel güvenlik
sudo ufw default deny incoming
sudo ufw default allow outgoing
sudo ufw allow ssh
sudo ufw allow 80/tcp
sudo ufw allow 443/tcp
sudo ufw enable
```

---

## 📊 İzleme ve Loglama

### Log Yapılandırması

```python
# logging_config.py
import logging
import os

def setup_logging():
    log_dir = '/opt/fuzzy-trading/logs'
    os.makedirs(log_dir, exist_ok=True)
    
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler(f'{log_dir}/app.log'),
            logging.StreamHandler()
        ]
    )
```

### Log Rotasyonu

```bash
# /etc/logrotate.d/fuzzy-trading
/opt/fuzzy-trading/logs/*.log {
    daily
    rotate 14
    compress
    delaycompress
    missingok
    notifempty
    create 0640 www-data www-data
}
```

### Sağlık Kontrolü Endpoint'i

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

---

## ⚡ Performans Optimizasyonu

### Önbellek Stratejisi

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

### Performans Metrikleri

| Metrik | Hedef | İzleme |
|--------|-------|--------|
| Sayfa Yükleme | <3s | Streamlit metrics |
| API Yanıt | <500ms | Custom logging |
| Bellek | <500MB | Docker stats |
| CPU | <50% | htop/Docker stats |

### Önerilen Ayarlar

```python
# Performans için önerilen yapılandırma

# API cache süresi (saniye)
API_CACHE_TTL = 60

# Risk profili cache (saniye)
RISK_CACHE_TTL = 3600

# Maksimum tarihçe veri (gün)
MAX_HISTORY_DAYS = 365

# Batch size
BATCH_SIZE = 100
```

---

## 🔧 Sorun Giderme

### Yaygın Sorunlar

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

### Hata Kodları ve Çözümler

| Hata | Olası Neden | Çözüm |
|------|-------------|-------|
| `ConnectionError` | API erişilemiyor | Ağ bağlantısı kontrol |
| `TimeoutError` | API yavaş yanıt | Timeout değeri artır |
| `429 Too Many Requests` | Rate limit aşıldı | Bekleme süresini artır |
| `sqlite3.OperationalError` | DB kilitli | Bağlantıları kontrol et |
| `MemoryError` | Yetersiz RAM | Container memory limit artır |

### Tanılama Komutları

```bash
# Servis durumu
sudo systemctl status fuzzy-trading

# Logları görüntüle
sudo journalctl -u fuzzy-trading -f

# Docker logları
docker-compose logs -f --tail=100

# Bellek kullanımı
docker stats fuzzy-trading

# Bağlantı testi
curl -I http://localhost:8501/_stcore/health
```

### Veritabanı Bakımı

```bash
# SQLite bakımı
sqlite3 /opt/fuzzy-trading/data/user_data.db "VACUUM;"
sqlite3 /opt/fuzzy-trading/data/user_data.db "ANALYZE;"
```

---

## 📋 Deployment Kontrol Listesi

### Pre-Deployment

- [ ] Sistem gereksinimleri karşılandı
- [ ] Python 3.8+ kurulu
- [ ] Tüm bağımlılıklar yüklendi
- [ ] Testler geçti
- [ ] Yapılandırma dosyaları hazır

### Deployment

- [ ] Kod production sunucuya aktarıldı
- [ ] Sanal ortam oluşturuldu
- [ ] Bağımlılıklar yüklendi
- [ ] Service/Container yapılandırıldı
- [ ] Nginx/Proxy ayarlandı
- [ ] SSL sertifikası eklendi

### Post-Deployment

- [ ] Sağlık kontrolü başarılı
- [ ] Dashboard erişilebilir
- [ ] API bağlantıları çalışıyor
- [ ] Loglar yazılıyor
- [ ] İzleme aktif
- [ ] Backup planı hazır

---

## 📞 Destek

Sorunlar için:
1. [GitHub Issues](https://github.com/ludopoly/fuzzy-crypto-trading/issues)
2. Logs: `/opt/fuzzy-trading/logs/app.log`
3. Dokümantasyon: Bu dizin

---

**Versiyon:** 4.0  
**Son Güncelleme:** 2025
