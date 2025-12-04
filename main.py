"""
Bulanık Mantık ile Kripto Al/Sat Karar Destek Sistemi

Bu dosya, sistemin ana giriş noktasıdır.
Hem komut satırı hem de web arayüzü olarak çalışabilir.

Kullanım:
    # Komut satırı testi
    python main.py test
    
    # Web arayüzünü başlat
    python main.py run
    
    # Tek bir analiz yap
    python main.py analyze --volatility 35 --rsi 28 --sentiment 0.4 --panic 20

Modüller:
    - src/fuzzy/: Bulanık mantık sistemi
    - src/data/: Veri kaynakları ve göstergeler
    - src/ui/: Web arayüzü

Yazar: Bilgisayar Mühendisliği 4. Sınıf Öğrencisi
Ders: Bulanık Mantık
Dönem: 2024-2025 Güz
"""

import sys
import argparse
import os

# Proje kök dizinini path'e ekle
project_root = os.path.dirname(os.path.abspath(__file__))
if project_root not in sys.path:
    sys.path.insert(0, project_root)


def run_analysis(volatility: float, rsi: float, sentiment: float, panic: float):
    """
    Tek bir analiz yapar ve sonuçları yazdırır.
    
    Args:
        volatility: Volatilite değeri (0-100)
        rsi: RSI değeri (0-100)
        sentiment: Duygu skoru (-1 ile +1)
        panic: Panik seviyesi (0-100)
    """
    from src.fuzzy.engine import FuzzyTradingEngine
    
    print("\n" + "=" * 60)
    print("🎯 BULANIK MANTIK KRİPTO AL/SAT ANALİZİ")
    print("=" * 60)
    
    # Motor oluştur
    engine = FuzzyTradingEngine()
    
    # Analiz yap
    print(f"\n📊 GİRİŞ DEĞERLERİ:")
    print(f"   • Volatilite: %{volatility}")
    print(f"   • RSI: {rsi}")
    print(f"   • Duygu Skoru: {sentiment:+.2f}")
    print(f"   • Panik Seviyesi: %{panic}")
    
    result = engine.evaluate(
        volatility=volatility,
        rsi=rsi,
        sentiment=sentiment,
        panic_level=panic
    )
    
    print(f"\n🎯 SONUÇLAR:")
    print(f"   {result['decision_emoji']} Karar: {result['decision']}")
    print(f"   📈 Karar Skoru: {result['decision_score']:.1f}/100")
    print(f"   {result['risk_emoji']} Risk: {result['risk']}")
    print(f"   📊 Risk Skoru: {result['risk_score']:.1f}/100")
    print(f"   🎯 Güven: %{result['confidence']*100:.0f}")
    
    print(f"\n📋 AKTİF KURALLAR:")
    for rule in result.get('active_rules', []):
        print(f"   ✓ {rule}")
    
    print(f"\n💡 ÖNERİ:")
    recommendation = engine.get_recommendation_text(result)
    for line in recommendation.split('\n'):
        if line.strip():
            print(f"   {line}")
    
    print("\n" + "=" * 60)
    print("⚠️  Bu bir yatırım tavsiyesi değildir!")
    print("=" * 60 + "\n")
    
    return result


def run_test_suite():
    """Test senaryolarını çalıştırır."""
    from src.fuzzy.engine import run_test_scenarios
    
    print("\n🧪 TEST SENARYOLARI ÇALIŞTIRILIYOR...\n")
    run_test_scenarios()


def run_web_dashboard():
    """Streamlit web arayüzünü başlatır."""
    import subprocess
    
    dashboard_path = os.path.join(project_root, 'src', 'ui', 'dashboard.py')
    
    print("\n🌐 Web arayüzü başlatılıyor...")
    print("   Tarayıcınızda http://localhost:8501 adresine gidin")
    print("   Durdurmak için Ctrl+C tuşlarına basın\n")
    
    try:
        subprocess.run([sys.executable, '-m', 'streamlit', 'run', dashboard_path])
    except KeyboardInterrupt:
        print("\n\n👋 Web arayüzü kapatıldı.")
    except FileNotFoundError:
        print("\n❌ Streamlit bulunamadı. Lütfen yükleyin:")
        print("   pip install streamlit")


def run_demo():
    """Demo senaryoları çalıştırır."""
    print("\n" + "=" * 60)
    print("🎓 BULANIK MANTIK KRİPTO KARAR SİSTEMİ - DEMO")
    print("=" * 60)
    
    scenarios = [
        {
            'name': '📈 Mükemmel Alım Fırsatı',
            'desc': 'RSI çok düşük, haberler pozitif, panik yok',
            'params': (15, 22, 0.6, 10)
        },
        {
            'name': '📊 Normal Piyasa',
            'desc': 'Tüm göstergeler ortalama',
            'params': (40, 50, 0.0, 25)
        },
        {
            'name': '🔴 Panik Satışı',
            'desc': 'Yüksek volatilite, RSI yüksek, haberler negatif, panik var',
            'params': (75, 78, -0.7, 85)
        },
        {
            'name': '⚠️ Karışık Sinyaller',
            'desc': 'RSI düşük ama haberler negatif',
            'params': (50, 25, -0.4, 40)
        },
        {
            'name': '💎 Cesur Kontrarian',
            'desc': 'Herkes paniklerken, RSI dipte, haberler henüz olumsuz',
            'params': (65, 18, -0.2, 90)
        }
    ]
    
    from src.fuzzy.engine import FuzzyTradingEngine
    engine = FuzzyTradingEngine()
    
    for scenario in scenarios:
        print(f"\n{'─' * 60}")
        print(f"\n🎬 {scenario['name']}")
        print(f"   {scenario['desc']}")
        
        vol, rsi, sent, panic = scenario['params']
        print(f"\n   Girdiler: Vol={vol}%, RSI={rsi}, Duygu={sent:+.1f}, Panik={panic}%")
        
        result = engine.evaluate(vol, rsi, sent, panic)
        
        print(f"\n   ➡️ {result['decision_emoji']} {result['decision']} "
              f"(Skor: {result['decision_score']:.1f})")
        print(f"   ➡️ {result['risk_emoji']} Risk: {result['risk']} "
              f"(Skor: {result['risk_score']:.1f})")
    
    print(f"\n{'─' * 60}")
    print(f"\n📊 Toplam Kural Sayısı: {engine.get_rule_count()}")
    print("=" * 60 + "\n")


def print_help():
    """Yardım mesajını yazdırır."""
    help_text = """
╔══════════════════════════════════════════════════════════════╗
║  🎯 BULANIK MANTIK KRİPTO AL/SAT KARAR SİSTEMİ               ║
╠══════════════════════════════════════════════════════════════╣
║                                                              ║
║  KULLANIM:                                                   ║
║    python main.py <komut> [seçenekler]                       ║
║                                                              ║
║  KOMUTLAR:                                                   ║
║    run       Web arayüzünü başlat (Streamlit)                ║
║    test      Test senaryolarını çalıştır                     ║
║    demo      Demo senaryolarını göster                       ║
║    analyze   Tek bir analiz yap                              ║
║    help      Bu yardım mesajını göster                       ║
║                                                              ║
║  ANALYZE SEÇENEKLER:                                         ║
║    --volatility, -v  Volatilite (0-100)                      ║
║    --rsi, -r         RSI değeri (0-100)                      ║
║    --sentiment, -s   Duygu skoru (-1 ile +1)                 ║
║    --panic, -p       Panik seviyesi (0-100)                  ║
║                                                              ║
║  ÖRNEKLER:                                                   ║
║    python main.py run                                        ║
║    python main.py demo                                       ║
║    python main.py analyze -v 35 -r 28 -s 0.4 -p 20           ║
║                                                              ║
╚══════════════════════════════════════════════════════════════╝
"""
    print(help_text)


def main():
    """Ana giriş noktası."""
    parser = argparse.ArgumentParser(
        description='Bulanık Mantık Kripto Al/Sat Sistemi',
        add_help=False
    )
    
    parser.add_argument('command', nargs='?', default='help',
                        choices=['run', 'test', 'demo', 'analyze', 'help'],
                        help='Çalıştırılacak komut')
    
    # Analyze seçenekleri
    parser.add_argument('--volatility', '-v', type=float, default=35,
                        help='Volatilite değeri (0-100)')
    parser.add_argument('--rsi', '-r', type=float, default=50,
                        help='RSI değeri (0-100)')
    parser.add_argument('--sentiment', '-s', type=float, default=0.0,
                        help='Duygu skoru (-1 ile +1)')
    parser.add_argument('--panic', '-p', type=float, default=25,
                        help='Panik seviyesi (0-100)')
    
    args = parser.parse_args()
    
    if args.command == 'run':
        run_web_dashboard()
    elif args.command == 'test':
        run_test_suite()
    elif args.command == 'demo':
        run_demo()
    elif args.command == 'analyze':
        run_analysis(args.volatility, args.rsi, args.sentiment, args.panic)
    else:
        print_help()


if __name__ == "__main__":
    main()
