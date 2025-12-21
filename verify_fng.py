"""Korku Endeksi Doğrulama"""
import sys
sys.path.insert(0, '.')
import requests
from src.data.crypto_api import CryptoAPI

print("="*70)
print("KORKU ENDEKSİ DOĞRULAMA")
print("="*70)

# 1. Dashboard API fonksiyonu
print("\n1️⃣ DASHBOARD API FONKSİYONU:")
api = CryptoAPI()
fng = api.get_fear_greed_index()
print(f"   Değer: {fng['value']}")
print(f"   Sınıf: {fng['value_classification']}")
print(f"   Timestamp: {fng.get('timestamp', 'N/A')}")

# 2. Direkt API çağrısı
print("\n2️⃣ DİREKT API ÇAĞRISI:")
print("   URL: https://api.alternative.me/fng/")
response = requests.get('https://api.alternative.me/fng/')
data = response.json()

print(f"   Status Code: {response.status_code}")
print(f"   Raw Data: {data}")

if 'data' in data and len(data['data']) > 0:
    latest = data['data'][0]
    print(f"\n   ✅ En Güncel Veri:")
    print(f"      Değer: {latest['value']}")
    print(f"      Sınıf: {latest['value_classification']}")
    print(f"      Timestamp: {latest['timestamp']}")
    
    # Karşılaştırma
    print(f"\n3️⃣ KARŞILAŞTIRMA:")
    if str(fng['value']) == str(latest['value']):
        print(f"   ✅ DOĞRU - Değerler eşleşiyor: {fng['value']}")
    else:
        print(f"   ❌ FARKLI!")
        print(f"      Dashboard: {fng['value']}")
        print(f"      API: {latest['value']}")

# 3. Web sitesi kontrolü
print(f"\n4️⃣ WEB SİTESİ KONTROLÜ:")
print(f"   https://alternative.me/crypto/fear-and-greed-index/")
print(f"   Lütfen bu siteyi açıp değeri kontrol edin.")
print(f"   Bizim değerimiz: {fng['value']}")

print("\n" + "="*70)
