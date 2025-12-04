"""
Bulanık Mantık Kural Tabanı

Bu modül, kripto al/sat karar sisteminin IF-THEN kurallarını içerir.
Kurallar, yatırımcı psikolojisi ve teknik analiz bilgisine dayanır.

Kural Mantığı:
    - RSI aşırı satımda + pozitif haberler = AL sinyali
    - RSI aşırı alımda + negatif haberler = SAT sinyali
    - Yüksek panik + negatif duygu = YÜKSEK RİSK
    - Düşük volatilite + normal RSI = DÜŞÜK RİSK

Toplam: 27 kural tanımlanmıştır.
"""

from skfuzzy import control as ctrl
from .variables import FuzzyVariables


class FuzzyRules:
    """
    Bulanık mantık kural tabanını yönetir.
    
    Bu sınıf, giriş değişkenlerine göre karar ve risk çıktılarını
    belirleyen IF-THEN kurallarını tanımlar.
    
    Attributes:
        variables: FuzzyVariables instance
        rules: Tanımlanmış kural listesi
        control_system: skfuzzy kontrol sistemi
    """
    
    def __init__(self, variables: FuzzyVariables = None):
        """
        Kural tabanını başlatır.
        
        Args:
            variables: FuzzyVariables instance. None ise yeni oluşturulur.
        """
        self.variables = variables if variables else FuzzyVariables()
        self.rules = []
        self._create_rules()
        self._create_control_system()
    
    def _create_rules(self):
        """Tüm bulanık kuralları tanımlar."""
        
        v = self.variables  # Kısaltma
        
        # ============================================================
        # BÖLÜM 1: GÜÇLÜ AL KURALLARI (Agresif alım fırsatları)
        # ============================================================
        
        # Kural 1: Klasik dip alım fırsatı
        # RSI aşırı satımda + haberler pozitif + panik düşük = Mükemmel alım
        self.rules.append(ctrl.Rule(
            v.rsi['asiri_satim'] & v.sentiment['pozitif'] & v.panic['dusuk'],
            (v.decision['guclu_al'], v.risk['dusuk'])
        ))
        
        # Kural 2: Düşük volatilitede dip alım
        # RSI aşırı satımda + düşük volatilite = İstikrarlı dip
        self.rules.append(ctrl.Rule(
            v.rsi['asiri_satim'] & v.volatility['dusuk'] & v.panic['dusuk'],
            (v.decision['guclu_al'], v.risk['dusuk'])
        ))
        
        # Kural 3: Panik sonrası toparlanma (kontrarian)
        # Önceden panik olmuş + şimdi haberler pozitif + RSI düşük
        self.rules.append(ctrl.Rule(
            v.rsi['asiri_satim'] & v.sentiment['pozitif'] & v.panic['orta'],
            (v.decision['guclu_al'], v.risk['orta'])
        ))
        
        # ============================================================
        # BÖLÜM 2: AL KURALLARI (Normal alım sinyalleri)
        # ============================================================
        
        # Kural 4: RSI düşük + nötr ortam
        self.rules.append(ctrl.Rule(
            v.rsi['asiri_satim'] & v.sentiment['notr'] & v.volatility['dusuk'],
            (v.decision['al'], v.risk['dusuk'])
        ))
        
        # Kural 5: RSI düşük + orta volatilite
        self.rules.append(ctrl.Rule(
            v.rsi['asiri_satim'] & v.volatility['orta'] & v.panic['dusuk'],
            (v.decision['al'], v.risk['orta'])
        ))
        
        # Kural 6: Normal RSI + çok pozitif haberler + düşük panik
        self.rules.append(ctrl.Rule(
            v.rsi['normal'] & v.sentiment['pozitif'] & v.panic['dusuk'],
            (v.decision['al'], v.risk['dusuk'])
        ))
        
        # Kural 7: Yüksek panik ama pozitif haberler (cesur alım)
        self.rules.append(ctrl.Rule(
            v.rsi['asiri_satim'] & v.sentiment['pozitif'] & v.panic['yuksek'],
            (v.decision['al'], v.risk['yuksek'])
        ))
        
        # Kural 8: Çok yüksek panik + RSI dip = Kontrarian fırsat
        self.rules.append(ctrl.Rule(
            v.rsi['asiri_satim'] & v.panic['cok_yuksek'] & v.sentiment['notr'],
            (v.decision['al'], v.risk['cok_yuksek'])
        ))
        
        # ============================================================
        # BÖLÜM 3: GÖZLEMLE KURALLARI (Bekle ve gör)
        # ============================================================
        
        # Kural 9: Tam orta durum - belirsizlik
        self.rules.append(ctrl.Rule(
            v.rsi['normal'] & v.sentiment['notr'] & v.volatility['orta'],
            (v.decision['gozlemle'], v.risk['orta'])
        ))
        
        # Kural 10: Normal RSI + düşük volatilite + nötr haberler
        self.rules.append(ctrl.Rule(
            v.rsi['normal'] & v.volatility['dusuk'] & v.sentiment['notr'],
            (v.decision['gozlemle'], v.risk['dusuk'])
        ))
        
        # Kural 11: Normal RSI + düşük panik
        self.rules.append(ctrl.Rule(
            v.rsi['normal'] & v.panic['dusuk'] & v.volatility['orta'],
            (v.decision['gozlemle'], v.risk['dusuk'])
        ))
        
        # Kural 12: Karışık sinyaller - negatif haber ama düşük RSI
        self.rules.append(ctrl.Rule(
            v.rsi['asiri_satim'] & v.sentiment['negatif'] & v.panic['dusuk'],
            (v.decision['gozlemle'], v.risk['orta'])
        ))
        
        # Kural 13: Yüksek volatilite + normal diğer göstergeler
        self.rules.append(ctrl.Rule(
            v.rsi['normal'] & v.volatility['yuksek'] & v.sentiment['notr'],
            (v.decision['gozlemle'], v.risk['yuksek'])
        ))
        
        # Kural 14: Orta panik + normal RSI
        self.rules.append(ctrl.Rule(
            v.rsi['normal'] & v.panic['orta'] & v.sentiment['notr'],
            (v.decision['gozlemle'], v.risk['orta'])
        ))
        
        # ============================================================
        # BÖLÜM 4: SAT KURALLARI (Normal satış sinyalleri)
        # ============================================================
        
        # Kural 15: RSI aşırı alım + nötr ortam
        self.rules.append(ctrl.Rule(
            v.rsi['asiri_alim'] & v.sentiment['notr'] & v.volatility['orta'],
            (v.decision['sat'], v.risk['orta'])
        ))
        
        # Kural 16: RSI aşırı alım + yüksek volatilite
        self.rules.append(ctrl.Rule(
            v.rsi['asiri_alim'] & v.volatility['yuksek'],
            (v.decision['sat'], v.risk['yuksek'])
        ))
        
        # Kural 17: Normal RSI + negatif haberler + orta panik
        self.rules.append(ctrl.Rule(
            v.rsi['normal'] & v.sentiment['negatif'] & v.panic['orta'],
            (v.decision['sat'], v.risk['orta'])
        ))
        
        # Kural 18: RSI aşırı alım + orta panik
        self.rules.append(ctrl.Rule(
            v.rsi['asiri_alim'] & v.panic['orta'] & v.sentiment['notr'],
            (v.decision['sat'], v.risk['orta'])
        ))
        
        # Kural 19: Yüksek panik + negatif haberler (panik satışı)
        self.rules.append(ctrl.Rule(
            v.panic['yuksek'] & v.sentiment['negatif'] & v.rsi['normal'],
            (v.decision['sat'], v.risk['yuksek'])
        ))
        
        # ============================================================
        # BÖLÜM 5: GÜÇLÜ SAT KURALLARI (Acil çıkış sinyalleri)
        # ============================================================
        
        # Kural 20: Klasik tepe satışı
        # RSI aşırı alım + haberler negatif + panik yüksek
        self.rules.append(ctrl.Rule(
            v.rsi['asiri_alim'] & v.sentiment['negatif'] & v.panic['yuksek'],
            (v.decision['guclu_sat'], v.risk['cok_yuksek'])
        ))
        
        # Kural 21: Çok yüksek panik + negatif haberler
        self.rules.append(ctrl.Rule(
            v.panic['cok_yuksek'] & v.sentiment['negatif'],
            (v.decision['guclu_sat'], v.risk['cok_yuksek'])
        ))
        
        # Kural 22: RSI aşırı alım + çok yüksek panik
        self.rules.append(ctrl.Rule(
            v.rsi['asiri_alim'] & v.panic['cok_yuksek'],
            (v.decision['guclu_sat'], v.risk['cok_yuksek'])
        ))
        
        # Kural 23: Yüksek volatilite + yüksek panik + negatif duygu
        self.rules.append(ctrl.Rule(
            v.volatility['yuksek'] & v.panic['yuksek'] & v.sentiment['negatif'],
            (v.decision['guclu_sat'], v.risk['cok_yuksek'])
        ))
        
        # Kural 24: RSI tepe + pozitif haber ama yüksek volatilite (kar al)
        self.rules.append(ctrl.Rule(
            v.rsi['asiri_alim'] & v.sentiment['pozitif'] & v.volatility['yuksek'],
            (v.decision['sat'], v.risk['orta'])
        ))
        
        # ============================================================
        # BÖLÜM 6: ÖZEL DURUM KURALLARI
        # ============================================================
        
        # Kural 25: Düşük her şey = Sakin piyasa, bekle
        self.rules.append(ctrl.Rule(
            v.volatility['dusuk'] & v.panic['dusuk'] & v.rsi['normal'],
            (v.decision['gozlemle'], v.risk['dusuk'])
        ))
        
        # Kural 26: RSI aşırı alım + düşük volatilite = Zararsız tepe
        self.rules.append(ctrl.Rule(
            v.rsi['asiri_alim'] & v.volatility['dusuk'] & v.panic['dusuk'],
            (v.decision['gozlemle'], v.risk['dusuk'])
        ))
        
        # Kural 27: Tüm göstergeler pozitif = Trend devam
        self.rules.append(ctrl.Rule(
            v.rsi['normal'] & v.sentiment['pozitif'] & v.volatility['dusuk'] & v.panic['dusuk'],
            (v.decision['al'], v.risk['dusuk'])
        ))
    
    def _create_control_system(self):
        """Kontrol sistemini oluşturur."""
        self.control_system = ctrl.ControlSystem(self.rules)
    
    def get_rule_count(self) -> int:
        """Tanımlı kural sayısını döndürür."""
        return len(self.rules)
    
    def get_rules_description(self) -> list:
        """
        Tüm kuralların açıklamalarını döndürür.
        Dashboard'da göstermek için kullanılır.
        
        Returns:
            Kural açıklamalarının listesi
        """
        descriptions = [
            # GÜÇLÜ AL
            ("GÜÇLÜ AL", "RSI aşırı satım + Pozitif haberler + Düşük panik", "Mükemmel dip alım fırsatı"),
            ("GÜÇLÜ AL", "RSI aşırı satım + Düşük volatilite + Düşük panik", "İstikrarlı dip fırsatı"),
            ("GÜÇLÜ AL", "RSI aşırı satım + Pozitif haberler + Orta panik", "Toparlanma sinyali"),
            
            # AL
            ("AL", "RSI aşırı satım + Nötr haberler + Düşük volatilite", "Güvenli dip alımı"),
            ("AL", "RSI aşırı satım + Orta volatilite + Düşük panik", "Orta riskli alım"),
            ("AL", "Normal RSI + Pozitif haberler + Düşük panik", "Trend takip alımı"),
            ("AL", "RSI aşırı satım + Pozitif haberler + Yüksek panik", "Cesur kontrarian alım"),
            ("AL", "RSI aşırı satım + Çok yüksek panik + Nötr haberler", "Ekstrem kontrarian fırsat"),
            
            # GÖZLEMLE
            ("GÖZLEMLE", "Normal RSI + Nötr haberler + Orta volatilite", "Belirsizlik, bekle"),
            ("GÖZLEMLE", "Normal RSI + Düşük volatilite + Nötr haberler", "Sakin piyasa"),
            ("GÖZLEMLE", "Normal RSI + Düşük panik + Orta volatilite", "Stabil durum"),
            ("GÖZLEMLE", "RSI aşırı satım + Negatif haberler + Düşük panik", "Karışık sinyaller"),
            ("GÖZLEMLE", "Normal RSI + Yüksek volatilite + Nötr haberler", "Volatil ama yönsüz"),
            ("GÖZLEMLE", "Normal RSI + Orta panik + Nötr haberler", "Orta gerilim"),
            
            # SAT
            ("SAT", "RSI aşırı alım + Nötr haberler + Orta volatilite", "Tepe bölgesi"),
            ("SAT", "RSI aşırı alım + Yüksek volatilite", "Volatil tepe, kar al"),
            ("SAT", "Normal RSI + Negatif haberler + Orta panik", "Kötüleşen ortam"),
            ("SAT", "RSI aşırı alım + Orta panik + Nötr haberler", "Panikli tepe"),
            ("SAT", "Yüksek panik + Negatif haberler + Normal RSI", "Panik satışı"),
            
            # GÜÇLÜ SAT
            ("GÜÇLÜ SAT", "RSI aşırı alım + Negatif haberler + Yüksek panik", "Acil çıkış!"),
            ("GÜÇLÜ SAT", "Çok yüksek panik + Negatif haberler", "Piyasa çöküşü"),
            ("GÜÇLÜ SAT", "RSI aşırı alım + Çok yüksek panik", "Ekstrem tepe"),
            ("GÜÇLÜ SAT", "Yüksek volatilite + Yüksek panik + Negatif haberler", "Kaotik düşüş"),
            ("SAT", "RSI aşırı alım + Pozitif haberler + Yüksek volatilite", "Kar realizasyonu"),
            
            # ÖZEL DURUMLAR
            ("GÖZLEMLE", "Düşük volatilite + Düşük panik + Normal RSI", "Sıkıcı piyasa"),
            ("GÖZLEMLE", "RSI aşırı alım + Düşük volatilite + Düşük panik", "Zararsız tepe"),
            ("AL", "Normal RSI + Pozitif haberler + Düşük vol. + Düşük panik", "Trend devamı"),
        ]
        
        return descriptions


if __name__ == "__main__":
    # Test: Kuralları oluştur
    rules = FuzzyRules()
    
    print(f"Toplam {rules.get_rule_count()} kural tanımlandı.\n")
    
    print("Kural Açıklamaları:")
    print("-" * 80)
    for i, (decision, condition, explanation) in enumerate(rules.get_rules_description(), 1):
        print(f"{i:2}. [{decision:10}] {condition}")
        print(f"    → {explanation}")
        print()
