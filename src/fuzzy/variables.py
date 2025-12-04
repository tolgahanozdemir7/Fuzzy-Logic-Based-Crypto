"""
Bulanık Mantık Değişkenleri ve Üyelik Fonksiyonları

Bu modül, kripto al/sat karar sisteminin giriş ve çıkış değişkenlerini tanımlar.
Her değişken için üyelik fonksiyonları (membership functions) oluşturulur.

Giriş Değişkenleri:
    - Volatilite (0-100): Fiyat değişkenliği
    - RSI (0-100): Relative Strength Index
    - Duygu Skoru (-1 ile +1): Haber sentiment analizi
    - Panik Seviyesi (0-100): Hacim anomalileri

Çıkış Değişkenleri:
    - Karar (0-100): Al/Sat/Gözlemle kararı
    - Risk Skoru (0-100): İşlem risk seviyesi
"""

import numpy as np
import skfuzzy as fuzz
from skfuzzy import control as ctrl


class FuzzyVariables:
    """
    Bulanık mantık sisteminin değişkenlerini ve üyelik fonksiyonlarını yönetir.
    
    Attributes:
        volatility: Volatilite giriş değişkeni
        rsi: RSI giriş değişkeni
        sentiment: Duygu skoru giriş değişkeni
        panic: Panik seviyesi giriş değişkeni
        decision: Karar çıkış değişkeni
        risk: Risk skoru çıkış değişkeni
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
        
        # Üyelik fonksiyonları (Üçgen - trimf)
        self.volatility['dusuk'] = fuzz.trimf(self.volatility.universe, [0, 0, 30])
        self.volatility['orta'] = fuzz.trimf(self.volatility.universe, [20, 50, 80])
        self.volatility['yuksek'] = fuzz.trimf(self.volatility.universe, [70, 100, 100])
        
        # ==================== RSI ====================
        # Aralık: 0-100 (standart RSI değerleri)
        # RSI < 30: Aşırı satım (oversold) - Potansiyel alım fırsatı
        # RSI > 70: Aşırı alım (overbought) - Potansiyel satım sinyali
        self.rsi = ctrl.Antecedent(np.arange(0, 101, 1), 'rsi')
        
        self.rsi['asiri_satim'] = fuzz.trimf(self.rsi.universe, [0, 0, 35])
        self.rsi['normal'] = fuzz.trimf(self.rsi.universe, [25, 50, 75])
        self.rsi['asiri_alim'] = fuzz.trimf(self.rsi.universe, [65, 100, 100])
        
        # ==================== DUYGU SKORU ====================
        # Aralık: -1 ile +1 (negatif: kötü haberler, pozitif: iyi haberler)
        # -1.0 ile +1.0 arasını 0.01 adımlarla
        self.sentiment = ctrl.Antecedent(np.arange(-1, 1.01, 0.01), 'sentiment')
        
        self.sentiment['negatif'] = fuzz.trimf(self.sentiment.universe, [-1, -1, -0.2])
        self.sentiment['notr'] = fuzz.trimf(self.sentiment.universe, [-0.4, 0, 0.4])
        self.sentiment['pozitif'] = fuzz.trimf(self.sentiment.universe, [0.2, 1, 1])
        
        # ==================== PANİK SEVİYESİ ====================
        # Aralık: 0-100 (hacim sıçraması yüzdesi)
        # Normal hacim = 0-25, Yüksek panik = 75-100
        self.panic = ctrl.Antecedent(np.arange(0, 101, 1), 'panic')
        
        self.panic['dusuk'] = fuzz.trimf(self.panic.universe, [0, 0, 30])
        self.panic['orta'] = fuzz.trimf(self.panic.universe, [20, 45, 70])
        self.panic['yuksek'] = fuzz.trimf(self.panic.universe, [55, 75, 90])
        self.panic['cok_yuksek'] = fuzz.trimf(self.panic.universe, [80, 100, 100])
    
    def _create_output_variables(self):
        """Çıkış değişkenlerini ve üyelik fonksiyonlarını oluşturur."""
        
        # ==================== KARAR ====================
        # Aralık: 0-100
        # 0-20: Güçlü Sat, 20-40: Sat, 40-60: Gözlemle, 60-80: Al, 80-100: Güçlü Al
        self.decision = ctrl.Consequent(np.arange(0, 101, 1), 'decision')
        
        self.decision['guclu_sat'] = fuzz.trimf(self.decision.universe, [0, 0, 25])
        self.decision['sat'] = fuzz.trimf(self.decision.universe, [15, 30, 45])
        self.decision['gozlemle'] = fuzz.trimf(self.decision.universe, [35, 50, 65])
        self.decision['al'] = fuzz.trimf(self.decision.universe, [55, 70, 85])
        self.decision['guclu_al'] = fuzz.trimf(self.decision.universe, [75, 100, 100])
        
        # ==================== RİSK SKORU ====================
        # Aralık: 0-100 (düşük risk = güvenli, yüksek risk = tehlikeli)
        self.risk = ctrl.Consequent(np.arange(0, 101, 1), 'risk')
        
        self.risk['dusuk'] = fuzz.trimf(self.risk.universe, [0, 0, 30])
        self.risk['orta'] = fuzz.trimf(self.risk.universe, [20, 45, 70])
        self.risk['yuksek'] = fuzz.trimf(self.risk.universe, [55, 75, 90])
        self.risk['cok_yuksek'] = fuzz.trimf(self.risk.universe, [80, 100, 100])
    
    def get_all_variables(self):
        """Tüm değişkenleri bir dictionary olarak döndürür."""
        return {
            'inputs': {
                'volatility': self.volatility,
                'rsi': self.rsi,
                'sentiment': self.sentiment,
                'panic': self.panic
            },
            'outputs': {
                'decision': self.decision,
                'risk': self.risk
            }
        }
    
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
                'terms': ['dusuk', 'orta', 'yuksek'],
                'term_names': ['Düşük', 'Orta', 'Yüksek'],
                'description': 'Fiyat değişkenliği yüzdesi'
            },
            'rsi': {
                'name': 'RSI',
                'range': (0, 100),
                'unit': '',
                'terms': ['asiri_satim', 'normal', 'asiri_alim'],
                'term_names': ['Aşırı Satım', 'Normal', 'Aşırı Alım'],
                'description': 'Relative Strength Index göstergesi'
            },
            'sentiment': {
                'name': 'Duygu Skoru',
                'range': (-1, 1),
                'unit': '',
                'terms': ['negatif', 'notr', 'pozitif'],
                'term_names': ['Negatif', 'Nötr', 'Pozitif'],
                'description': 'Haber duygu analizi sonucu'
            },
            'panic': {
                'name': 'Panik Seviyesi',
                'range': (0, 100),
                'unit': '%',
                'terms': ['dusuk', 'orta', 'yuksek', 'cok_yuksek'],
                'term_names': ['Düşük', 'Orta', 'Yüksek', 'Çok Yüksek'],
                'description': 'Hacim anomalisi bazlı panik göstergesi'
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
                'terms': ['dusuk', 'orta', 'yuksek', 'cok_yuksek'],
                'term_names': ['Düşük', 'Orta', 'Yüksek', 'Çok Yüksek'],
                'description': 'İşlemin risk seviyesi'
            }
        }


def visualize_variables(variables: FuzzyVariables, save_path: str = None):
    """
    Üyelik fonksiyonlarını görselleştirir.
    
    Args:
        variables: FuzzyVariables instance
        save_path: Görsellerin kaydedileceği klasör yolu (opsiyonel)
    """
    import matplotlib.pyplot as plt
    
    fig, axes = plt.subplots(3, 2, figsize=(14, 12))
    fig.suptitle('Bulanık Mantık Üyelik Fonksiyonları', fontsize=16, fontweight='bold')
    
    # Volatilite
    variables.volatility.view(ax=axes[0, 0])
    axes[0, 0].set_title('Volatilite')
    axes[0, 0].set_xlabel('Değer (%)')
    axes[0, 0].set_ylabel('Üyelik Derecesi')
    
    # RSI
    variables.rsi.view(ax=axes[0, 1])
    axes[0, 1].set_title('RSI (Relative Strength Index)')
    axes[0, 1].set_xlabel('Değer')
    axes[0, 1].set_ylabel('Üyelik Derecesi')
    
    # Duygu Skoru
    variables.sentiment.view(ax=axes[1, 0])
    axes[1, 0].set_title('Duygu Skoru')
    axes[1, 0].set_xlabel('Değer (-1: Negatif, +1: Pozitif)')
    axes[1, 0].set_ylabel('Üyelik Derecesi')
    
    # Panik Seviyesi
    variables.panic.view(ax=axes[1, 1])
    axes[1, 1].set_title('Panik Seviyesi')
    axes[1, 1].set_xlabel('Değer (%)')
    axes[1, 1].set_ylabel('Üyelik Derecesi')
    
    # Karar
    variables.decision.view(ax=axes[2, 0])
    axes[2, 0].set_title('Karar (Çıkış)')
    axes[2, 0].set_xlabel('Değer')
    axes[2, 0].set_ylabel('Üyelik Derecesi')
    
    # Risk
    variables.risk.view(ax=axes[2, 1])
    axes[2, 1].set_title('Risk Skoru (Çıkış)')
    axes[2, 1].set_xlabel('Değer (%)')
    axes[2, 1].set_ylabel('Üyelik Derecesi')
    
    plt.tight_layout()
    
    if save_path:
        plt.savefig(save_path, dpi=150, bbox_inches='tight')
        print(f"Görsel kaydedildi: {save_path}")
    
    return fig


if __name__ == "__main__":
    # Test: Değişkenleri oluştur ve görselleştir
    variables = FuzzyVariables()
    
    print("Bulanık Değişkenler başarıyla oluşturuldu!")
    print("\nGiriş Değişkenleri:")
    for name, var in variables.get_all_variables()['inputs'].items():
        print(f"  - {name}: {var.universe.min()} - {var.universe.max()}")
    
    print("\nÇıkış Değişkenleri:")
    for name, var in variables.get_all_variables()['outputs'].items():
        print(f"  - {name}: {var.universe.min()} - {var.universe.max()}")
    
    # Görselleştir
    try:
        fig = visualize_variables(variables)
        import matplotlib.pyplot as plt
        plt.show()
    except Exception as e:
        print(f"Görselleştirme hatası (muhtemelen GUI yok): {e}")
