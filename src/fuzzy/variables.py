"""
Gelişmiş Bulanık Mantık Değişkenleri ve Üyelik Fonksiyonları

Bu modül, profesyonel kripto al/sat karar sisteminin
giriş ve çıkış değişkenlerini tanımlar.

Giriş Değişkenleri (7):
    - Volatilite (0-100): Fiyat değişkenliği
    - RSI (0-100): Relative Strength Index
    - Duygu Skoru (-1 ile +1): Haber sentiment analizi
    - Panik Seviyesi (0-100): Hacim anomalileri
    - Trend (-100 ile +100): Fiyat trend yönü ve gücü
    - Kullanıcı Risk Toleransı (0-100): Kişisel risk profili
    - Portföy Exposure (0-100): Mevcut pozisyon durumu

Çıkış Değişkenleri (4):
    - Karar (0-100): Al/Sat/Gözlemle kararı
    - Risk Skoru (0-100): İşlem risk seviyesi
    - Pozisyon Boyutu (0-100): Önerilen pozisyon büyüklüğü
    - Güven (0-100): Sinyal güvenilirliği
"""

import numpy as np
import skfuzzy as fuzz
from skfuzzy import control as ctrl


class AdvancedFuzzyVariables:
    """
    Gelişmiş bulanık mantık sisteminin değişkenlerini ve üyelik fonksiyonlarını yönetir.
    
    7 giriş değişkeni ve 4 çıkış değişkeni içerir.
    Her değişken için trapez ve üçgen üyelik fonksiyonları kullanılır.
    
    Attributes:
        # Giriş Değişkenleri
        volatility: Volatilite giriş değişkeni (0-100)
        rsi: RSI giriş değişkeni (0-100)
        sentiment: Duygu skoru giriş değişkeni (-1 ile +1)
        panic: Panik seviyesi giriş değişkeni (0-100)
        trend: Trend giriş değişkeni (-100 ile +100)
        user_risk_tolerance: Kullanıcı risk toleransı (0-100)
        portfolio_exposure: Portföy exposure (0-100)
        
        # Çıkış Değişkenleri
        decision: Karar çıkış değişkeni (0-100)
        risk: Risk skoru çıkış değişkeni (0-100)
        position_size: Pozisyon boyutu çıkış değişkeni (0-100)
        confidence: Güven çıkış değişkeni (0-100)
    """
    
    def __init__(self):
        """Tüm bulanık değişkenleri ve üyelik fonksiyonlarını başlatır."""
        self._create_input_variables()
        self._create_output_variables()
    
    def _create_input_variables(self):
        """Giriş değişkenlerini ve üyelik fonksiyonlarını oluşturur."""
        
        # ==================== VOLATİLİTE ====================
        # Aralık: 0-100 (yüzde olarak fiyat değişkenliği)
        self.volatility = ctrl.Antecedent(np.arange(0, 101, 1), 'volatility')
        
        # Trapez ve üçgen üyelik fonksiyonları
        self.volatility['cok_dusuk'] = fuzz.trapmf(self.volatility.universe, [0, 0, 10, 20])
        self.volatility['dusuk'] = fuzz.trimf(self.volatility.universe, [10, 25, 40])
        self.volatility['orta'] = fuzz.trimf(self.volatility.universe, [30, 50, 70])
        self.volatility['yuksek'] = fuzz.trimf(self.volatility.universe, [60, 75, 90])
        self.volatility['cok_yuksek'] = fuzz.trapmf(self.volatility.universe, [80, 90, 100, 100])
        
        # ==================== RSI ====================
        # Aralık: 0-100 (standart RSI değerleri)
        self.rsi = ctrl.Antecedent(np.arange(0, 101, 1), 'rsi')
        
        self.rsi['asiri_satim'] = fuzz.trapmf(self.rsi.universe, [0, 0, 20, 35])
        self.rsi['dusuk'] = fuzz.trimf(self.rsi.universe, [25, 35, 50])
        self.rsi['normal'] = fuzz.trimf(self.rsi.universe, [40, 50, 60])
        self.rsi['yuksek'] = fuzz.trimf(self.rsi.universe, [50, 65, 75])
        self.rsi['asiri_alim'] = fuzz.trapmf(self.rsi.universe, [65, 80, 100, 100])
        
        # ==================== DUYGU SKORU ====================
        # Aralık: -1 ile +1
        self.sentiment = ctrl.Antecedent(np.arange(-1, 1.01, 0.01), 'sentiment')
        
        self.sentiment['cok_negatif'] = fuzz.trapmf(self.sentiment.universe, [-1, -1, -0.7, -0.4])
        self.sentiment['negatif'] = fuzz.trimf(self.sentiment.universe, [-0.6, -0.3, 0])
        self.sentiment['notr'] = fuzz.trimf(self.sentiment.universe, [-0.2, 0, 0.2])
        self.sentiment['pozitif'] = fuzz.trimf(self.sentiment.universe, [0, 0.3, 0.6])
        self.sentiment['cok_pozitif'] = fuzz.trapmf(self.sentiment.universe, [0.4, 0.7, 1, 1])
        
        # ==================== PANİK SEVİYESİ ====================
        # Aralık: 0-100 (hacim sıçraması yüzdesi)
        self.panic = ctrl.Antecedent(np.arange(0, 101, 1), 'panic')
        
        self.panic['yok'] = fuzz.trapmf(self.panic.universe, [0, 0, 10, 20])
        self.panic['dusuk'] = fuzz.trimf(self.panic.universe, [10, 25, 40])
        self.panic['orta'] = fuzz.trimf(self.panic.universe, [30, 50, 70])
        self.panic['yuksek'] = fuzz.trimf(self.panic.universe, [60, 75, 90])
        self.panic['ekstrem'] = fuzz.trapmf(self.panic.universe, [80, 90, 100, 100])
        
        # ==================== TREND ====================
        # Aralık: -100 ile +100 (negatif = düşüş, pozitif = yükseliş)
        self.trend = ctrl.Antecedent(np.arange(-100, 101, 1), 'trend')
        
        self.trend['guclu_dusus'] = fuzz.trapmf(self.trend.universe, [-100, -100, -70, -40])
        self.trend['dusus'] = fuzz.trimf(self.trend.universe, [-60, -30, 0])
        self.trend['yatay'] = fuzz.trimf(self.trend.universe, [-20, 0, 20])
        self.trend['yukselis'] = fuzz.trimf(self.trend.universe, [0, 30, 60])
        self.trend['guclu_yukselis'] = fuzz.trapmf(self.trend.universe, [40, 70, 100, 100])
        
        # ==================== KULLANICI RİSK TOLERANSI ====================
        # Aralık: 0-100 (kişisel risk profili skoru)
        self.user_risk_tolerance = ctrl.Antecedent(np.arange(0, 101, 1), 'user_risk_tolerance')
        
        self.user_risk_tolerance['konservatif'] = fuzz.trapmf(self.user_risk_tolerance.universe, [0, 0, 20, 40])
        self.user_risk_tolerance['dengeli'] = fuzz.trimf(self.user_risk_tolerance.universe, [30, 50, 70])
        self.user_risk_tolerance['agresif'] = fuzz.trapmf(self.user_risk_tolerance.universe, [60, 80, 100, 100])
        
        # ==================== PORTFÖY EXPOSURE ====================
        # Aralık: 0-100 (mevcut pozisyon yüzdesi)
        self.portfolio_exposure = ctrl.Antecedent(np.arange(0, 101, 1), 'portfolio_exposure')
        
        self.portfolio_exposure['bos'] = fuzz.trapmf(self.portfolio_exposure.universe, [0, 0, 5, 15])
        self.portfolio_exposure['dusuk'] = fuzz.trimf(self.portfolio_exposure.universe, [10, 25, 40])
        self.portfolio_exposure['orta'] = fuzz.trimf(self.portfolio_exposure.universe, [30, 50, 70])
        self.portfolio_exposure['yuksek'] = fuzz.trimf(self.portfolio_exposure.universe, [60, 80, 95])
        self.portfolio_exposure['asiri'] = fuzz.trapmf(self.portfolio_exposure.universe, [85, 95, 100, 100])
    
    def _create_output_variables(self):
        """Çıkış değişkenlerini ve üyelik fonksiyonlarını oluşturur."""
        
        # ==================== KARAR ====================
        # Aralık: 0-100
        self.decision = ctrl.Consequent(np.arange(0, 101, 1), 'decision')
        
        self.decision['guclu_sat'] = fuzz.trapmf(self.decision.universe, [0, 0, 10, 20])
        self.decision['sat'] = fuzz.trimf(self.decision.universe, [15, 30, 45])
        self.decision['gozlemle'] = fuzz.trimf(self.decision.universe, [35, 50, 65])
        self.decision['al'] = fuzz.trimf(self.decision.universe, [55, 70, 85])
        self.decision['guclu_al'] = fuzz.trapmf(self.decision.universe, [80, 90, 100, 100])
        
        # ==================== RİSK SKORU ====================
        # Aralık: 0-100 (düşük risk = güvenli, yüksek risk = tehlikeli)
        self.risk = ctrl.Consequent(np.arange(0, 101, 1), 'risk')
        
        self.risk['cok_dusuk'] = fuzz.trapmf(self.risk.universe, [0, 0, 10, 20])
        self.risk['dusuk'] = fuzz.trimf(self.risk.universe, [15, 25, 40])
        self.risk['orta'] = fuzz.trimf(self.risk.universe, [30, 50, 70])
        self.risk['yuksek'] = fuzz.trimf(self.risk.universe, [60, 75, 90])
        self.risk['cok_yuksek'] = fuzz.trapmf(self.risk.universe, [80, 90, 100, 100])
        
        # ==================== POZİSYON BOYUTU ====================
        # Aralık: 0-100 (sermayenin yüzdesi)
        self.position_size = ctrl.Consequent(np.arange(0, 101, 1), 'position_size')
        
        self.position_size['sifir'] = fuzz.trapmf(self.position_size.universe, [0, 0, 0, 5])
        self.position_size['cok_kucuk'] = fuzz.trimf(self.position_size.universe, [0, 10, 20])
        self.position_size['kucuk'] = fuzz.trimf(self.position_size.universe, [15, 25, 40])
        self.position_size['orta'] = fuzz.trimf(self.position_size.universe, [30, 50, 70])
        self.position_size['buyuk'] = fuzz.trimf(self.position_size.universe, [60, 75, 90])
        self.position_size['maksimum'] = fuzz.trapmf(self.position_size.universe, [80, 90, 100, 100])
        
        # ==================== GÜVEN ====================
        # Aralık: 0-100 (sinyal güvenilirliği)
        self.confidence = ctrl.Consequent(np.arange(0, 101, 1), 'confidence')
        
        self.confidence['cok_dusuk'] = fuzz.trapmf(self.confidence.universe, [0, 0, 15, 25])
        self.confidence['dusuk'] = fuzz.trimf(self.confidence.universe, [20, 35, 50])
        self.confidence['orta'] = fuzz.trimf(self.confidence.universe, [40, 55, 70])
        self.confidence['yuksek'] = fuzz.trimf(self.confidence.universe, [60, 75, 85])
        self.confidence['cok_yuksek'] = fuzz.trapmf(self.confidence.universe, [80, 90, 100, 100])
    
    def get_all_variables(self):
        """Tüm değişkenleri bir dictionary olarak döndürür."""
        return {
            'inputs': {
                'volatility': self.volatility,
                'rsi': self.rsi,
                'sentiment': self.sentiment,
                'panic': self.panic,
                'trend': self.trend,
                'user_risk_tolerance': self.user_risk_tolerance,
                'portfolio_exposure': self.portfolio_exposure
            },
            'outputs': {
                'decision': self.decision,
                'risk': self.risk,
                'position_size': self.position_size,
                'confidence': self.confidence
            }
        }
    
    def get_input_count(self) -> int:
        """Giriş değişkeni sayısını döndürür."""
        return 7
    
    def get_output_count(self) -> int:
        """Çıkış değişkeni sayısını döndürür."""
        return 4
    
    def get_membership_info(self):
        """
        Tüm üyelik fonksiyonları hakkında bilgi döndürür.
        Dashboard görselleştirmesi için kullanılır.
        """
        return {
            'volatility': {
                'name': 'Volatilite',
                'range': (0, 100),
                'unit': '%',
                'terms': ['cok_dusuk', 'dusuk', 'orta', 'yuksek', 'cok_yuksek'],
                'term_names': ['Çok Düşük', 'Düşük', 'Orta', 'Yüksek', 'Çok Yüksek'],
                'description': 'Fiyat değişkenliği yüzdesi'
            },
            'rsi': {
                'name': 'RSI',
                'range': (0, 100),
                'unit': '',
                'terms': ['asiri_satim', 'dusuk', 'normal', 'yuksek', 'asiri_alim'],
                'term_names': ['Aşırı Satım', 'Düşük', 'Normal', 'Yüksek', 'Aşırı Alım'],
                'description': 'Relative Strength Index göstergesi'
            },
            'sentiment': {
                'name': 'Duygu Skoru',
                'range': (-1, 1),
                'unit': '',
                'terms': ['cok_negatif', 'negatif', 'notr', 'pozitif', 'cok_pozitif'],
                'term_names': ['Çok Negatif', 'Negatif', 'Nötr', 'Pozitif', 'Çok Pozitif'],
                'description': 'Haber duygu analizi sonucu'
            },
            'panic': {
                'name': 'Panik Seviyesi',
                'range': (0, 100),
                'unit': '%',
                'terms': ['yok', 'dusuk', 'orta', 'yuksek', 'ekstrem'],
                'term_names': ['Yok', 'Düşük', 'Orta', 'Yüksek', 'Ekstrem'],
                'description': 'Hacim anomalisi bazlı panik göstergesi'
            },
            'trend': {
                'name': 'Trend',
                'range': (-100, 100),
                'unit': '',
                'terms': ['guclu_dusus', 'dusus', 'yatay', 'yukselis', 'guclu_yukselis'],
                'term_names': ['Güçlü Düşüş', 'Düşüş', 'Yatay', 'Yükseliş', 'Güçlü Yükseliş'],
                'description': 'Fiyat trend yönü ve gücü'
            },
            'user_risk_tolerance': {
                'name': 'Risk Toleransı',
                'range': (0, 100),
                'unit': '',
                'terms': ['konservatif', 'dengeli', 'agresif'],
                'term_names': ['Konservatif', 'Dengeli', 'Agresif'],
                'description': 'Kullanıcı kişisel risk profili'
            },
            'portfolio_exposure': {
                'name': 'Portföy Exposure',
                'range': (0, 100),
                'unit': '%',
                'terms': ['bos', 'dusuk', 'orta', 'yuksek', 'asiri'],
                'term_names': ['Boş', 'Düşük', 'Orta', 'Yüksek', 'Aşırı'],
                'description': 'Mevcut pozisyon yüzdesi'
            },
            'decision': {
                'name': 'Karar',
                'range': (0, 100),
                'unit': '',
                'terms': ['guclu_sat', 'sat', 'gozlemle', 'al', 'guclu_al'],
                'term_names': ['Güçlü Sat', 'Sat', 'Gözlemle', 'Al', 'Güçlü Al'],
                'description': 'Sistem tarafından üretilen al/sat kararı'
            },
            'risk': {
                'name': 'Risk Skoru',
                'range': (0, 100),
                'unit': '%',
                'terms': ['cok_dusuk', 'dusuk', 'orta', 'yuksek', 'cok_yuksek'],
                'term_names': ['Çok Düşük', 'Düşük', 'Orta', 'Yüksek', 'Çok Yüksek'],
                'description': 'İşlemin risk seviyesi'
            },
            'position_size': {
                'name': 'Pozisyon Boyutu',
                'range': (0, 100),
                'unit': '%',
                'terms': ['sifir', 'cok_kucuk', 'kucuk', 'orta', 'buyuk', 'maksimum'],
                'term_names': ['Sıfır', 'Çok Küçük', 'Küçük', 'Orta', 'Büyük', 'Maksimum'],
                'description': 'Önerilen pozisyon büyüklüğü'
            },
            'confidence': {
                'name': 'Güven',
                'range': (0, 100),
                'unit': '%',
                'terms': ['cok_dusuk', 'dusuk', 'orta', 'yuksek', 'cok_yuksek'],
                'term_names': ['Çok Düşük', 'Düşük', 'Orta', 'Yüksek', 'Çok Yüksek'],
                'description': 'Sinyal güvenilirliği'
            }
        }


# Geriye uyumluluk için eski sınıf ismi
FuzzyVariables = AdvancedFuzzyVariables


if __name__ == "__main__":
    # Test
    variables = AdvancedFuzzyVariables()
    
    print("Gelişmiş Bulanık Değişkenler")
    print("=" * 50)
    
    print(f"\nGiriş Değişkeni Sayısı: {variables.get_input_count()}")
    print(f"Çıkış Değişkeni Sayısı: {variables.get_output_count()}")
    
    all_vars = variables.get_all_variables()
    
    print("\nGiriş Değişkenleri:")
    for name, var in all_vars['inputs'].items():
        terms = list(var.terms.keys())
        print(f"  - {name}: {var.universe.min()} - {var.universe.max()} ({len(terms)} küme)")
    
    print("\nÇıkış Değişkenleri:")
    for name, var in all_vars['outputs'].items():
        terms = list(var.terms.keys())
        print(f"  - {name}: {var.universe.min()} - {var.universe.max()} ({len(terms)} küme)")
