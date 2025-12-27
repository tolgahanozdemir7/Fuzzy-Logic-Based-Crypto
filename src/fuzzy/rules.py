"""
Gelişmiş Bulanık Mantık Kural Tabanı

Bu modül, profesyonel kripto al/sat karar sisteminin IF-THEN kurallarını içerir.
52 kural ile kapsamlı bir karar sistemi oluşturulmuştur.

Kural Kategorileri:
    1. Trend Takip Kuralları (10): Güçlü trendlerde pozisyon
    2. Kontrarian Kuralları (10): Aşırı alım/satımda ters pozisyon
    3. Risk Yönetimi Kuralları (12): Portföy ve risk bazlı kararlar
    4. Kişiselleştirilmiş Kurallar (10): Kullanıcı profiline göre
    5. Panik/Fırsat Kuralları (8): Ekstrem durumlarda kararlar
    6. Pozisyon Boyutlandırma Kuralları (2): Optimal pozisyon hesaplama
"""

from skfuzzy import control as ctrl
from .variables import AdvancedFuzzyVariables


class AdvancedFuzzyRules:
    """
    Gelişmiş bulanık mantık kural tabanını yönetir.
    
    52 IF-THEN kuralı ile kapsamlı bir karar sistemi sağlar.
    Her kural, 4 çıkış değişkenini de etkiler.
    
    Attributes:
        variables: AdvancedFuzzyVariables instance
        rules: Tanımlanmış kural listesi
        control_system: skfuzzy kontrol sistemi
    """
    
    def __init__(self, variables: AdvancedFuzzyVariables = None):
        """
        Kural tabanını başlatır.
        
        Args:
            variables: AdvancedFuzzyVariables instance. None ise yeni oluşturulur.
        """
        self.variables = variables if variables else AdvancedFuzzyVariables()
        self.rules = []
        self._create_all_rules()
        self._create_control_system()
    
    def _create_all_rules(self):
        """Tüm kural kategorilerini oluşturur."""
        self._create_trend_following_rules()
        self._create_contrarian_rules()
        self._create_risk_management_rules()
        self._create_personalized_rules()
        self._create_panic_opportunity_rules()
        self._create_position_sizing_rules()
    
    def _create_trend_following_rules(self):
        """
        Trend Takip Kuralları (10 kural)
        
        Güçlü trendlerde pozisyon almayı teşvik eder.
        """
        v = self.variables
        
        # Kural 1: Güçlü yükseliş trendi + düşük panik = Güçlü Al
        self.rules.append(ctrl.Rule(
            v.trend['guclu_yukselis'] & v.panic['yok'] & v.rsi['normal'],
            (v.decision['guclu_al'], v.risk['dusuk'], 
             v.position_size['buyuk'], v.confidence['yuksek'])
        ))
        
        # Kural 2: Yükseliş trendi + pozitif duygu = Al
        self.rules.append(ctrl.Rule(
            v.trend['yukselis'] & v.sentiment['pozitif'] & v.panic['dusuk'],
            (v.decision['al'], v.risk['dusuk'], 
             v.position_size['orta'], v.confidence['yuksek'])
        ))
        
        # Kural 3: Güçlü düşüş trendi + yüksek panik = Güçlü Sat
        self.rules.append(ctrl.Rule(
            v.trend['guclu_dusus'] & v.panic['yuksek'] & v.sentiment['negatif'],
            (v.decision['guclu_sat'], v.risk['cok_yuksek'], 
             v.position_size['sifir'], v.confidence['yuksek'])
        ))
        
        # Kural 4: Düşüş trendi + negatif duygu = Sat
        self.rules.append(ctrl.Rule(
            v.trend['dusus'] & v.sentiment['negatif'] & v.panic['orta'],
            (v.decision['sat'], v.risk['yuksek'], 
             v.position_size['kucuk'], v.confidence['orta'])
        ))
        
        # Kural 5: Yatay trend + nötr haberler = Gözlemle
        self.rules.append(ctrl.Rule(
            v.trend['yatay'] & v.sentiment['notr'] & v.volatility['orta'],
            (v.decision['gozlemle'], v.risk['orta'], 
             v.position_size['kucuk'], v.confidence['dusuk'])
        ))
        
        # Kural 6: Güçlü yükseliş + yüksek RSI = Dikkatli Al (tepe riski)
        self.rules.append(ctrl.Rule(
            v.trend['guclu_yukselis'] & v.rsi['yuksek'] & v.volatility['yuksek'],
            (v.decision['gozlemle'], v.risk['yuksek'], 
             v.position_size['cok_kucuk'], v.confidence['dusuk'])
        ))
        
        # Kural 7: Yükseliş + düşük volatilite = Güvenli Al
        self.rules.append(ctrl.Rule(
            v.trend['yukselis'] & v.volatility['dusuk'] & v.panic['yok'],
            (v.decision['al'], v.risk['cok_dusuk'], 
             v.position_size['orta'], v.confidence['cok_yuksek'])
        ))
        
        # Kural 8: Düşüş + yüksek volatilite = Riskli Sat
        self.rules.append(ctrl.Rule(
            v.trend['dusus'] & v.volatility['yuksek'] & v.sentiment['notr'],
            (v.decision['sat'], v.risk['yuksek'], 
             v.position_size['cok_kucuk'], v.confidence['orta'])
        ))
        
        # Kural 9: Yatay + düşük volatilite = Bekle
        self.rules.append(ctrl.Rule(
            v.trend['yatay'] & v.volatility['cok_dusuk'] & v.panic['yok'],
            (v.decision['gozlemle'], v.risk['cok_dusuk'], 
             v.position_size['kucuk'], v.confidence['dusuk'])
        ))
        
        # Kural 10: Güçlü düşüş + düşük volatilite = Trend devam
        self.rules.append(ctrl.Rule(
            v.trend['guclu_dusus'] & v.volatility['dusuk'] & v.panic['dusuk'],
            (v.decision['sat'], v.risk['orta'], 
             v.position_size['kucuk'], v.confidence['yuksek'])
        ))
    
    def _create_contrarian_rules(self):
        """
        Kontrarian Kuralları (10 kural)
        
        Aşırı alım/satım durumlarında ters pozisyon önerir.
        """
        v = self.variables
        
        # Kural 11: Aşırı satım + pozitif duygu = Güçlü Al (dip alım)
        self.rules.append(ctrl.Rule(
            v.rsi['asiri_satim'] & v.sentiment['pozitif'] & v.panic['dusuk'],
            (v.decision['guclu_al'], v.risk['dusuk'], 
             v.position_size['buyuk'], v.confidence['cok_yuksek'])
        ))
        
        # Kural 12: Aşırı satım + nötr duygu = Al
        self.rules.append(ctrl.Rule(
            v.rsi['asiri_satim'] & v.sentiment['notr'] & v.volatility['orta'],
            (v.decision['al'], v.risk['orta'], 
             v.position_size['orta'], v.confidence['yuksek'])
        ))
        
        # Kural 13: Aşırı alım + negatif duygu = Güçlü Sat (tepe satışı)
        self.rules.append(ctrl.Rule(
            v.rsi['asiri_alim'] & v.sentiment['negatif'] & v.panic['yuksek'],
            (v.decision['guclu_sat'], v.risk['cok_yuksek'], 
             v.position_size['sifir'], v.confidence['cok_yuksek'])
        ))
        
        # Kural 14: Aşırı alım + nötr duygu = Sat
        self.rules.append(ctrl.Rule(
            v.rsi['asiri_alim'] & v.sentiment['notr'] & v.volatility['orta'],
            (v.decision['sat'], v.risk['orta'], 
             v.position_size['kucuk'], v.confidence['yuksek'])
        ))
        
        # Kural 15: Aşırı satım + negatif duygu = Dikkatli (düşen bıçak)
        self.rules.append(ctrl.Rule(
            v.rsi['asiri_satim'] & v.sentiment['negatif'] & v.trend['guclu_dusus'],
            (v.decision['gozlemle'], v.risk['cok_yuksek'], 
             v.position_size['cok_kucuk'], v.confidence['dusuk'])
        ))
        
        # Kural 16: Aşırı alım + pozitif duygu = Kar Al
        self.rules.append(ctrl.Rule(
            v.rsi['asiri_alim'] & v.sentiment['pozitif'] & v.panic['dusuk'],
            (v.decision['gozlemle'], v.risk['orta'], 
             v.position_size['orta'], v.confidence['orta'])
        ))
        
        # Kural 17: Aşırı satım + ekstrem panik = Cesur kontrarian fırsat
        self.rules.append(ctrl.Rule(
            v.rsi['asiri_satim'] & v.panic['ekstrem'] & v.trend['guclu_dusus'],
            (v.decision['al'], v.risk['cok_yuksek'], 
             v.position_size['kucuk'], v.confidence['dusuk'])
        ))
        
        # Kural 18: RSI normal + çok pozitif duygu = Al
        self.rules.append(ctrl.Rule(
            v.rsi['normal'] & v.sentiment['cok_pozitif'] & v.panic['yok'],
            (v.decision['al'], v.risk['dusuk'], 
             v.position_size['orta'], v.confidence['yuksek'])
        ))
        
        # Kural 19: RSI normal + çok negatif duygu = Sat
        self.rules.append(ctrl.Rule(
            v.rsi['normal'] & v.sentiment['cok_negatif'] & v.panic['orta'],
            (v.decision['sat'], v.risk['orta'], 
             v.position_size['kucuk'], v.confidence['yuksek'])
        ))
        
        # Kural 20: RSI düşük + yükseliş trendi = Potansiyel dönüş
        self.rules.append(ctrl.Rule(
            v.rsi['dusuk'] & v.trend['yukselis'] & v.sentiment['notr'],
            (v.decision['al'], v.risk['orta'], 
             v.position_size['orta'], v.confidence['orta'])
        ))
    
    def _create_risk_management_rules(self):
        """
        Risk Yönetimi Kuralları (12 kural)
        
        Portföy ve risk durumuna göre pozisyon yönetimi.
        """
        v = self.variables
        
        # Kural 21: Aşırı exposure + herhangi satış sinyali = Güçlü Sat
        self.rules.append(ctrl.Rule(
            v.portfolio_exposure['asiri'] & v.rsi['yuksek'],
            (v.decision['guclu_sat'], v.risk['cok_yuksek'], 
             v.position_size['sifir'], v.confidence['yuksek'])
        ))
        
        # Kural 22: Yüksek exposure + düşüş trendi = Sat
        self.rules.append(ctrl.Rule(
            v.portfolio_exposure['yuksek'] & v.trend['dusus'],
            (v.decision['sat'], v.risk['yuksek'], 
             v.position_size['cok_kucuk'], v.confidence['yuksek'])
        ))
        
        # Kural 23: Boş portföy + aşırı satım = Güçlü Al fırsatı
        self.rules.append(ctrl.Rule(
            v.portfolio_exposure['bos'] & v.rsi['asiri_satim'] & v.sentiment['pozitif'],
            (v.decision['guclu_al'], v.risk['dusuk'], 
             v.position_size['buyuk'], v.confidence['cok_yuksek'])
        ))
        
        # Kural 24: Düşük exposure + al sinyali = Al
        self.rules.append(ctrl.Rule(
            v.portfolio_exposure['dusuk'] & v.trend['yukselis'] & v.rsi['normal'],
            (v.decision['al'], v.risk['dusuk'], 
             v.position_size['orta'], v.confidence['yuksek'])
        ))
        
        # Kural 25: Orta exposure + yatay trend = Bekle
        self.rules.append(ctrl.Rule(
            v.portfolio_exposure['orta'] & v.trend['yatay'] & v.volatility['orta'],
            (v.decision['gozlemle'], v.risk['orta'], 
             v.position_size['kucuk'], v.confidence['orta'])
        ))
        
        # Kural 26: Yüksek volatilite + yüksek exposure = Risk azalt
        self.rules.append(ctrl.Rule(
            v.volatility['cok_yuksek'] & v.portfolio_exposure['yuksek'],
            (v.decision['sat'], v.risk['cok_yuksek'], 
             v.position_size['sifir'], v.confidence['yuksek'])
        ))
        
        # Kural 27: Düşük volatilite + düşük exposure = Pozisyon al
        self.rules.append(ctrl.Rule(
            v.volatility['cok_dusuk'] & v.portfolio_exposure['dusuk'] & v.rsi['normal'],
            (v.decision['al'], v.risk['cok_dusuk'], 
             v.position_size['orta'], v.confidence['orta'])
        ))
        
        # Kural 28: Ekstrem panik + herhangi exposure = Koru
        self.rules.append(ctrl.Rule(
            v.panic['ekstrem'] & v.portfolio_exposure['orta'],
            (v.decision['gozlemle'], v.risk['cok_yuksek'], 
             v.position_size['cok_kucuk'], v.confidence['dusuk'])
        ))
        
        # Kural 29: Yüksek panik + yüksek exposure = Acil çık
        self.rules.append(ctrl.Rule(
            v.panic['yuksek'] & v.portfolio_exposure['yuksek'] & v.trend['dusus'],
            (v.decision['guclu_sat'], v.risk['cok_yuksek'], 
             v.position_size['sifir'], v.confidence['cok_yuksek'])
        ))
        
        # Kural 30: Düşük panik + boş portföy + al sinyali = Büyük pozisyon
        self.rules.append(ctrl.Rule(
            v.panic['yok'] & v.portfolio_exposure['bos'] & v.trend['yukselis'],
            (v.decision['al'], v.risk['dusuk'], 
             v.position_size['buyuk'], v.confidence['yuksek'])
        ))
        
        # Kural 31: Orta volatilite + orta exposure = Dengeli
        self.rules.append(ctrl.Rule(
            v.volatility['orta'] & v.portfolio_exposure['orta'] & v.rsi['normal'],
            (v.decision['gozlemle'], v.risk['orta'], 
             v.position_size['kucuk'], v.confidence['orta'])
        ))
        
        # Kural 32: Aşırı exposure + güçlü yükseliş = Kar al
        self.rules.append(ctrl.Rule(
            v.portfolio_exposure['asiri'] & v.trend['guclu_yukselis'] & v.rsi['yuksek'],
            (v.decision['sat'], v.risk['orta'], 
             v.position_size['cok_kucuk'], v.confidence['yuksek'])
        ))
    
    def _create_personalized_rules(self):
        """
        Kişiselleştirilmiş Kurallar (10 kural)
        
        Kullanıcı risk profiline göre karar ayarlama.
        """
        v = self.variables
        
        # Kural 33: Konservatif + yüksek volatilite = Gözlemle
        self.rules.append(ctrl.Rule(
            v.user_risk_tolerance['konservatif'] & v.volatility['yuksek'],
            (v.decision['gozlemle'], v.risk['yuksek'], 
             v.position_size['sifir'], v.confidence['yuksek'])
        ))
        
        # Kural 34: Konservatif + düşük volatilite + al sinyali = Küçük al
        self.rules.append(ctrl.Rule(
            v.user_risk_tolerance['konservatif'] & v.volatility['dusuk'] & v.rsi['asiri_satim'],
            (v.decision['al'], v.risk['dusuk'], 
             v.position_size['kucuk'], v.confidence['yuksek'])
        ))
        
        # Kural 35: Agresif + aşırı satım = Büyük al
        self.rules.append(ctrl.Rule(
            v.user_risk_tolerance['agresif'] & v.rsi['asiri_satim'] & v.panic['orta'],
            (v.decision['guclu_al'], v.risk['yuksek'], 
             v.position_size['maksimum'], v.confidence['orta'])
        ))
        
        # Kural 36: Agresif + yükseliş trendi = Büyük pozisyon
        self.rules.append(ctrl.Rule(
            v.user_risk_tolerance['agresif'] & v.trend['guclu_yukselis'] & v.panic['dusuk'],
            (v.decision['guclu_al'], v.risk['orta'], 
             v.position_size['maksimum'], v.confidence['yuksek'])
        ))
        
        # Kural 37: Dengeli + normal koşullar = Orta pozisyon
        self.rules.append(ctrl.Rule(
            v.user_risk_tolerance['dengeli'] & v.rsi['normal'] & v.volatility['orta'],
            (v.decision['gozlemle'], v.risk['orta'], 
             v.position_size['orta'], v.confidence['orta'])
        ))
        
        # Kural 38: Konservatif + panik = Kesinlikle bekleme
        self.rules.append(ctrl.Rule(
            v.user_risk_tolerance['konservatif'] & v.panic['yuksek'],
            (v.decision['gozlemle'], v.risk['cok_yuksek'], 
             v.position_size['sifir'], v.confidence['cok_yuksek'])
        ))
        
        # Kural 39: Agresif + düşüş + yüksek panik = Cesur kontrarian
        self.rules.append(ctrl.Rule(
            v.user_risk_tolerance['agresif'] & v.trend['guclu_dusus'] & v.rsi['asiri_satim'],
            (v.decision['al'], v.risk['cok_yuksek'], 
             v.position_size['orta'], v.confidence['dusuk'])
        ))
        
        # Kural 40: Dengeli + güçlü sinyal = Takip et
        self.rules.append(ctrl.Rule(
            v.user_risk_tolerance['dengeli'] & v.trend['yukselis'] & v.sentiment['pozitif'],
            (v.decision['al'], v.risk['dusuk'], 
             v.position_size['orta'], v.confidence['yuksek'])
        ))
        
        # Kural 41: Konservatif + çok pozitif haberler = Küçük al
        self.rules.append(ctrl.Rule(
            v.user_risk_tolerance['konservatif'] & v.sentiment['cok_pozitif'] & v.panic['yok'],
            (v.decision['al'], v.risk['dusuk'], 
             v.position_size['kucuk'], v.confidence['orta'])
        ))
        
        # Kural 42: Agresif + her türlü düşüş = Agresif sat
        self.rules.append(ctrl.Rule(
            v.user_risk_tolerance['agresif'] & v.trend['guclu_dusus'] & v.sentiment['negatif'],
            (v.decision['guclu_sat'], v.risk['yuksek'], 
             v.position_size['sifir'], v.confidence['yuksek'])
        ))
    
    def _create_panic_opportunity_rules(self):
        """
        Panik ve Fırsat Kuralları (10 kural)
        
        Ekstrem piyasa koşullarında kararlar.
        """
        v = self.variables
        
        # Kural 43: Ekstrem panik + aşırı satım + pozitif duygu = Altın fırsat
        self.rules.append(ctrl.Rule(
            v.panic['ekstrem'] & v.rsi['asiri_satim'] & v.sentiment['pozitif'],
            (v.decision['guclu_al'], v.risk['yuksek'], 
             v.position_size['buyuk'], v.confidence['orta'])
        ))
        
        # Kural 44: Ekstrem panik + negatif duygu = Bekle
        self.rules.append(ctrl.Rule(
            v.panic['ekstrem'] & v.sentiment['cok_negatif'],
            (v.decision['gozlemle'], v.risk['cok_yuksek'], 
             v.position_size['sifir'], v.confidence['cok_yuksek'])
        ))
        
        # Kural 45: Panik yok + aşırı alım = Dikkat
        self.rules.append(ctrl.Rule(
            v.panic['yok'] & v.rsi['asiri_alim'] & v.sentiment['cok_pozitif'],
            (v.decision['gozlemle'], v.risk['orta'], 
             v.position_size['kucuk'], v.confidence['dusuk'])
        ))
        
        # Kural 46: Yüksek panik + aşırı satım = Potansiyel dip
        self.rules.append(ctrl.Rule(
            v.panic['yuksek'] & v.rsi['asiri_satim'] & v.trend['dusus'],
            (v.decision['gozlemle'], v.risk['yuksek'], 
             v.position_size['cok_kucuk'], v.confidence['dusuk'])
        ))
        
        # Kural 47: Düşük panik + aşırı satım = Güvenli dip
        self.rules.append(ctrl.Rule(
            v.panic['dusuk'] & v.rsi['asiri_satim'] & v.volatility['dusuk'],
            (v.decision['guclu_al'], v.risk['dusuk'], 
             v.position_size['buyuk'], v.confidence['cok_yuksek'])
        ))
        
        # Kural 48: Orta panik + normal RSI = Nötr
        self.rules.append(ctrl.Rule(
            v.panic['orta'] & v.rsi['normal'] & v.trend['yatay'],
            (v.decision['gozlemle'], v.risk['orta'], 
             v.position_size['kucuk'], v.confidence['orta'])
        ))
        
        # Kural 49: Ekstrem panik + güçlü düşüş = Kapitülasyon
        self.rules.append(ctrl.Rule(
            v.panic['ekstrem'] & v.trend['guclu_dusus'] & v.rsi['asiri_satim'],
            (v.decision['al'], v.risk['cok_yuksek'], 
             v.position_size['kucuk'], v.confidence['dusuk'])
        ))
        
        # Kural 50: Panik yok + güçlü yükseliş = FOMO dikkat
        self.rules.append(ctrl.Rule(
            v.panic['yok'] & v.trend['guclu_yukselis'] & v.rsi['asiri_alim'],
            (v.decision['gozlemle'], v.risk['yuksek'], 
             v.position_size['cok_kucuk'], v.confidence['orta'])
        ))
    
    def _create_position_sizing_rules(self):
        """
        Pozisyon Boyutlandırma Kuralları (ekstra)
        
        Pozisyon boyutu için ek kurallar.
        """
        v = self.variables
        
        # Kural 51: Tüm koşullar ideal = Maksimum güven
        self.rules.append(ctrl.Rule(
            v.rsi['asiri_satim'] & v.sentiment['cok_pozitif'] & 
            v.panic['yok'] & v.trend['yukselis'] & v.volatility['dusuk'],
            (v.decision['guclu_al'], v.risk['cok_dusuk'], 
             v.position_size['maksimum'], v.confidence['cok_yuksek'])
        ))
        
        # Kural 52: Tüm koşullar kötü = Minimum risk
        self.rules.append(ctrl.Rule(
            v.rsi['asiri_alim'] & v.sentiment['cok_negatif'] & 
            v.panic['ekstrem'] & v.trend['guclu_dusus'],
            (v.decision['guclu_sat'], v.risk['cok_yuksek'], 
             v.position_size['sifir'], v.confidence['cok_yuksek'])
        ))
        
        # === VARSAYILAN KURALLAR (Tüm alanı kapsamak için) ===
        
        # Kural 53: Normal RSI + Normal volatilite = Gözlemle (Varsayılan)
        self.rules.append(ctrl.Rule(
            v.rsi['normal'] & v.volatility['orta'],
            (v.decision['gozlemle'], v.risk['orta'], 
             v.position_size['kucuk'], v.confidence['orta'])
        ))
        
        # Kural 54: Normal RSI + Düşük volatilite = Hafif Al
        self.rules.append(ctrl.Rule(
            v.rsi['normal'] & v.volatility['dusuk'],
            (v.decision['gozlemle'], v.risk['dusuk'], 
             v.position_size['orta'], v.confidence['orta'])
        ))
        
        # Kural 55: Normal RSI + Yüksek volatilite = Dikkatli ol
        self.rules.append(ctrl.Rule(
            v.rsi['normal'] & v.volatility['yuksek'],
            (v.decision['gozlemle'], v.risk['yuksek'], 
             v.position_size['cok_kucuk'], v.confidence['dusuk'])
        ))
        
        # Kural 56: Aşırı satım tek başına = Potansiyel Al
        self.rules.append(ctrl.Rule(
            v.rsi['asiri_satim'],
            (v.decision['al'], v.risk['orta'], 
             v.position_size['orta'], v.confidence['orta'])
        ))
        
        # Kural 57: Aşırı alım tek başına = Potansiyel Sat
        self.rules.append(ctrl.Rule(
            v.rsi['asiri_alim'],
            (v.decision['sat'], v.risk['orta'], 
             v.position_size['kucuk'], v.confidence['orta'])
        ))
        
        # Kural 58: Düşük volatilite tek başına = Güvenli
        self.rules.append(ctrl.Rule(
            v.volatility['cok_dusuk'],
            (v.decision['gozlemle'], v.risk['dusuk'], 
             v.position_size['orta'], v.confidence['yuksek'])
        ))
        
        # Kural 59: Çok yüksek volatilite = Tehlikeli
        self.rules.append(ctrl.Rule(
            v.volatility['cok_yuksek'],
            (v.decision['gozlemle'], v.risk['cok_yuksek'], 
             v.position_size['cok_kucuk'], v.confidence['dusuk'])
        ))
        
        # === KULLANICI GİRDİSİ ÖNCELİKLİ KURALLAR ===
        # Bu kurallar sadece kullanıcı girdilerine yanıt verir (yüksek öncelik)
        
        # Kural 60: AŞIRI EXPOSURE = AZALT (kullanıcı %70+ pozisyonda)
        self.rules.append(ctrl.Rule(
            v.portfolio_exposure['asiri'],
            (v.decision['sat'], v.risk['cok_yuksek'], 
             v.position_size['sifir'], v.confidence['cok_yuksek'])
        ))
        
        # Kural 61: YÜKSEK EXPOSURE + KONSERVATİF = GÜÇLÜ SAT
        self.rules.append(ctrl.Rule(
            v.portfolio_exposure['yuksek'] & v.user_risk_tolerance['konservatif'],
            (v.decision['guclu_sat'], v.risk['cok_yuksek'], 
             v.position_size['sifir'], v.confidence['cok_yuksek'])
        ))
        
        # Kural 62: AŞIRI EXPOSURE + KONSERVATİF = ACİL ÇIKIŞ
        self.rules.append(ctrl.Rule(
            v.portfolio_exposure['asiri'] & v.user_risk_tolerance['konservatif'],
            (v.decision['guclu_sat'], v.risk['cok_yuksek'], 
             v.position_size['sifir'], v.confidence['cok_yuksek'])
        ))
        
        # Kural 63: ÇOK NEGATİF DUYGU = SAT (kullanıcı kötümser)
        self.rules.append(ctrl.Rule(
            v.sentiment['cok_negatif'],
            (v.decision['sat'], v.risk['yuksek'], 
             v.position_size['cok_kucuk'], v.confidence['yuksek'])
        ))
        
        # Kural 64: ÇOK POZİTİF DUYGU = AL (kullanıcı iyimser)
        self.rules.append(ctrl.Rule(
            v.sentiment['cok_pozitif'],
            (v.decision['al'], v.risk['dusuk'], 
             v.position_size['orta'], v.confidence['yuksek'])
        ))
        
        # Kural 65: BOŞ PORTFÖY + AGRESİF = GÜÇLÜ AL
        self.rules.append(ctrl.Rule(
            v.portfolio_exposure['bos'] & v.user_risk_tolerance['agresif'],
            (v.decision['guclu_al'], v.risk['orta'], 
             v.position_size['maksimum'], v.confidence['yuksek'])
        ))
        
        # Kural 66: NEGATİF DUYGU + YÜKSEK EXPOSURE = SAT
        self.rules.append(ctrl.Rule(
            v.sentiment['negatif'] & v.portfolio_exposure['yuksek'],
            (v.decision['sat'], v.risk['yuksek'], 
             v.position_size['kucuk'], v.confidence['yuksek'])
        ))
        
        # Kural 67: KONSERVATİF + ÇOK NEGATİF DUYGU = GÜÇLÜ SAT
        self.rules.append(ctrl.Rule(
            v.user_risk_tolerance['konservatif'] & v.sentiment['cok_negatif'],
            (v.decision['guclu_sat'], v.risk['cok_yuksek'], 
             v.position_size['sifir'], v.confidence['cok_yuksek'])
        ))
    
    def _create_control_system(self):
        """Kontrol sistemini oluşturur."""
        self.control_system = ctrl.ControlSystem(self.rules)
    
    def get_rule_count(self) -> int:
        """Tanımlı kural sayısını döndürür."""
        return len(self.rules)
    
    def get_rules_by_category(self) -> dict:
        """Kategorilere göre kural sayılarını döndürür."""
        return {
            'trend_following': 10,
            'contrarian': 10,
            'risk_management': 12,
            'personalized': 10,
            'panic_opportunity': 8,
            'position_sizing': 2,
            'total': self.get_rule_count()
        }
    
    def get_rules_description(self) -> list:
        """
        Tüm kuralların açıklamalarını döndürür.
        Dashboard'da göstermek için kullanılır.
        """
        return [
            # Trend Takip
            ("GÜÇLÜ AL", "Güçlü yükseliş + Düşük panik + Normal RSI", "Trend devamı"),
            ("AL", "Yükseliş + Pozitif duygu + Düşük panik", "Trend takibi"),
            ("GÜÇLÜ SAT", "Güçlü düşüş + Yüksek panik + Negatif duygu", "Trend tersine"),
            ("SAT", "Düşüş + Negatif duygu + Orta panik", "Düşüş devamı"),
            ("GÖZLEMLE", "Yatay + Nötr + Orta volatilite", "Belirsiz piyasa"),
            
            # Kontrarian
            ("GÜÇLÜ AL", "Aşırı satım + Pozitif duygu + Düşük panik", "Dip alım fırsatı"),
            ("AL", "Aşırı satım + Nötr duygu", "Potansiyel toparlanma"),
            ("GÜÇLÜ SAT", "Aşırı alım + Negatif duygu + Yüksek panik", "Tepe satışı"),
            ("SAT", "Aşırı alım + Nötr duygu", "Aşırı değerlenme"),
            
            # Risk Yönetimi
            ("GÜÇLÜ SAT", "Aşırı exposure + Yüksek RSI", "Portföy riski azaltma"),
            ("SAT", "Yüksek exposure + Düşüş trendi", "Pozisyon küçültme"),
            ("GÜÇLÜ AL", "Boş portföy + Aşırı satım + Pozitif duygu", "Fırsat değerlendirme"),
            
            # Kişiselleştirilmiş
            ("GÖZLEMLE", "Konservatif + Yüksek volatilite", "Risk kaçınma"),
            ("AL", "Agresif + Aşırı satım", "Agresif fırsat avcılığı"),
            ("GÜÇLÜ AL", "Agresif + Güçlü yükseliş", "Trend agresif takibi"),
            
            # Panik
            ("GÜÇLÜ AL", "Ekstrem panik + Aşırı satım + Pozitif", "Altın fırsat"),
            ("GÖZLEMLE", "Ekstrem panik + Çok negatif", "Bekle ve gör"),
            ("AL", "Kapitülasyon koşulları", "Cesur kontrarian"),
        ]


# Geriye uyumluluk
FuzzyRules = AdvancedFuzzyRules


if __name__ == "__main__":
    # Test
    rules = AdvancedFuzzyRules()
    
    print("Gelişmiş Bulanık Mantık Kural Tabanı")
    print("=" * 50)
    
    print(f"\nToplam Kural Sayısı: {rules.get_rule_count()}")
    
    categories = rules.get_rules_by_category()
    print("\nKategoriler:")
    for category, count in categories.items():
        print(f"  {category}: {count}")
