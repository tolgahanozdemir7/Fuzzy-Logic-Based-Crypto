"""
Kişisel Risk Profili

Bu modül, kullanıcının geçmiş trade performansından kişisel risk profilini
hesaplar. Bulanık mantık sistemi için user_risk_tolerance girdisi sağlar.

Risk profili faktörleri:
    - Kazanma oranı
    - Ortalama kâr/zarar
    - Maksimum drawdown
    - Trade frekansı
    - Risk davranışı (agresif/konservatif trade'ler)
"""

from datetime import datetime, timedelta
from typing import Dict, Optional, List
from dataclasses import dataclass
import math

from .models import Trade, TradeStatus, RiskLevel, TradeStatistics
from .database import get_database


@dataclass
class RiskMetrics:
    """
    Risk metriklerini içerir.
    
    Kullanıcının risk profilini belirlemek için kullanılır.
    """
    # Performans metrikleri
    win_rate: float = 0.0
    profit_factor: float = 0.0
    average_win_loss_ratio: float = 0.0
    
    # Risk metrikleri
    max_drawdown: float = 0.0
    volatility_of_returns: float = 0.0
    largest_loss_ratio: float = 0.0
    
    # Davranış metrikleri
    trade_frequency: float = 0.0  # Trade/gün
    average_hold_time: float = 0.0  # Saat
    consecutive_losses_tolerance: int = 0
    
    # Hesaplanan risk skoru
    risk_score: float = 50.0  # 0-100 (0=çok konservatif, 100=çok agresif)
    risk_level: RiskLevel = RiskLevel.MODERATE


class PersonalRiskProfile:
    """
    Kullanıcının kişisel risk profilini hesaplar ve yönetir.
    
    Trade geçmişini analiz ederek:
    - Risk toleransını belirler
    - Uygun pozisyon boyutunu önerir
    - Sistem kararlarını kişiselleştirir
    """
    
    def __init__(self, user_id: str = None):
        """
        Risk profilini başlatır.
        
        Args:
            user_id: Kullanıcı ID. None ise varsayılan kullanıcı.
        """
        self.db = get_database()
        
        if user_id is None:
            user = self.db.get_or_create_default_user()
            self.user_id = user.id
        else:
            self.user_id = user_id
        
        self._metrics: Optional[RiskMetrics] = None
        self._last_calculation: Optional[datetime] = None
    
    def calculate_risk_metrics(self, force_recalculate: bool = False) -> RiskMetrics:
        """
        Risk metriklerini hesaplar.
        
        Args:
            force_recalculate: True ise cache'i yoksay
        
        Returns:
            RiskMetrics: Hesaplanan metrikler
        """
        # Cache kontrolü (1 saat geçerli)
        if not force_recalculate and self._metrics and self._last_calculation:
            if (datetime.now() - self._last_calculation).seconds < 3600:
                return self._metrics
        
        trades = self.db.get_user_trades(self.user_id, limit=500)
        closed_trades = [t for t in trades if t.status == TradeStatus.CLOSED]
        
        metrics = RiskMetrics()
        
        if not closed_trades:
            self._metrics = metrics
            self._last_calculation = datetime.now()
            return metrics
        
        # ==================== PERFORMANS METRİKLERİ ====================
        
        wins = [t for t in closed_trades if t.pnl and t.pnl > 0]
        losses = [t for t in closed_trades if t.pnl and t.pnl < 0]
        
        # Win Rate
        metrics.win_rate = len(wins) / len(closed_trades) * 100 if closed_trades else 0
        
        # Profit Factor
        total_wins = sum(t.pnl for t in wins) if wins else 0
        total_losses = abs(sum(t.pnl for t in losses)) if losses else 0
        metrics.profit_factor = total_wins / total_losses if total_losses > 0 else 2.0
        
        # Average Win/Loss Ratio
        avg_win = sum(t.pnl for t in wins) / len(wins) if wins else 0
        avg_loss = abs(sum(t.pnl for t in losses) / len(losses)) if losses else 1
        metrics.average_win_loss_ratio = avg_win / avg_loss if avg_loss > 0 else 2.0
        
        # ==================== RİSK METRİKLERİ ====================
        
        # Max Drawdown
        metrics.max_drawdown = self._calculate_max_drawdown(closed_trades)
        
        # Volatility of Returns
        returns = [t.pnl_percentage for t in closed_trades if t.pnl_percentage]
        if returns:
            mean_return = sum(returns) / len(returns)
            variance = sum((r - mean_return) ** 2 for r in returns) / len(returns)
            metrics.volatility_of_returns = math.sqrt(variance)
        
        # Largest Loss Ratio
        if losses and closed_trades:
            largest_loss = min(t.pnl for t in losses)
            total_capital = sum(abs(t.entry_price * t.quantity) for t in closed_trades)
            if total_capital > 0:
                metrics.largest_loss_ratio = abs(largest_loss) / (total_capital / len(closed_trades)) * 100
        
        # ==================== DAVRANIŞ METRİKLERİ ====================
        
        # Trade Frequency (trade/gün)
        if len(closed_trades) >= 2:
            first_trade = min(t.timestamp for t in closed_trades)
            last_trade = max(t.timestamp for t in closed_trades)
            days = max((last_trade - first_trade).days, 1)
            metrics.trade_frequency = len(closed_trades) / days
        
        # Average Hold Time (saat)
        hold_times = []
        for t in closed_trades:
            if t.exit_timestamp:
                hold_time = (t.exit_timestamp - t.timestamp).total_seconds() / 3600
                hold_times.append(hold_time)
        metrics.average_hold_time = sum(hold_times) / len(hold_times) if hold_times else 24
        
        # Consecutive Losses Tolerance
        metrics.consecutive_losses_tolerance = self._calculate_max_consecutive_losses(closed_trades)
        
        # ==================== RİSK SKORU HESAPLAMA ====================
        
        metrics.risk_score = self._calculate_risk_score(metrics)
        metrics.risk_level = self._determine_risk_level(metrics.risk_score)
        
        self._metrics = metrics
        self._last_calculation = datetime.now()
        
        return metrics
    
    def _calculate_max_drawdown(self, trades: List[Trade]) -> float:
        """Maksimum drawdown hesaplar."""
        if not trades:
            return 0.0
        
        # Tarihe göre sırala
        sorted_trades = sorted(trades, key=lambda t: t.exit_timestamp or t.timestamp)
        
        cumulative_pnl = 0
        peak = 0
        max_dd = 0
        
        for trade in sorted_trades:
            if trade.pnl:
                cumulative_pnl += trade.pnl
                if cumulative_pnl > peak:
                    peak = cumulative_pnl
                drawdown = peak - cumulative_pnl
                if drawdown > max_dd:
                    max_dd = drawdown
        
        # Yüzdeye çevir
        if peak > 0:
            return (max_dd / peak) * 100
        return 0
    
    def _calculate_max_consecutive_losses(self, trades: List[Trade]) -> int:
        """Maksimum ardışık kayıp sayısını hesaplar."""
        sorted_trades = sorted(trades, key=lambda t: t.exit_timestamp or t.timestamp)
        
        max_consecutive = 0
        current_consecutive = 0
        
        for trade in sorted_trades:
            if trade.pnl and trade.pnl < 0:
                current_consecutive += 1
                max_consecutive = max(max_consecutive, current_consecutive)
            else:
                current_consecutive = 0
        
        return max_consecutive
    
    def _calculate_risk_score(self, metrics: RiskMetrics) -> float:
        """
        Risk skorunu hesaplar (0-100).
        
        Yüksek skor = Agresif
        Düşük skor = Konservatif
        """
        score = 50.0  # Başlangıç değeri
        
        # Win rate etkisi (-15 to +15)
        score += (metrics.win_rate - 50) * 0.3
        
        # Profit factor etkisi (-10 to +10)
        pf_effect = min(max((metrics.profit_factor - 1) * 10, -10), 10)
        score += pf_effect
        
        # Max drawdown etkisi (-20 to 0)
        dd_effect = -min(metrics.max_drawdown * 0.4, 20)
        score += dd_effect
        
        # Volatility etkisi (-10 to 0)
        vol_effect = -min(metrics.volatility_of_returns * 0.2, 10)
        score += vol_effect
        
        # Trade frequency etkisi (sık trade = agresif) (0 to +10)
        freq_effect = min(metrics.trade_frequency * 2, 10)
        score += freq_effect
        
        # Hold time etkisi (kısa hold = agresif) (-5 to +5)
        if metrics.average_hold_time < 24:  # 1 günden az
            score += 5
        elif metrics.average_hold_time > 168:  # 1 haftadan fazla
            score -= 5
        
        # Consecutive losses tolerance etkisi (-10 to 0)
        if metrics.consecutive_losses_tolerance > 5:
            score -= 10
        elif metrics.consecutive_losses_tolerance > 3:
            score -= 5
        
        # 0-100 arasına normalize et
        return max(min(score, 100), 0)
    
    def _determine_risk_level(self, score: float) -> RiskLevel:
        """Risk skorundan risk seviyesini belirler."""
        if score < 35:
            return RiskLevel.CONSERVATIVE
        elif score > 65:
            return RiskLevel.AGGRESSIVE
        else:
            return RiskLevel.MODERATE
    
    # ==================== PUBLIC METHODS ====================
    
    def get_risk_tolerance(self) -> float:
        """
        Kullanıcının risk toleransını 0-100 arasında döndürür.
        
        Bulanık mantık sistemi için user_risk_tolerance girdisi olarak kullanılır.
        """
        metrics = self.calculate_risk_metrics()
        return metrics.risk_score
    
    def get_risk_level(self) -> RiskLevel:
        """Kullanıcının risk seviyesini döndürür."""
        metrics = self.calculate_risk_metrics()
        return metrics.risk_level
    
    def get_recommended_position_size(self, capital: float, 
                                       base_allocation: float = 0.02) -> float:
        """
        Önerilen pozisyon boyutunu hesaplar.
        
        Args:
            capital: Toplam sermaye
            base_allocation: Temel pozisyon oranı (varsayılan %2)
        
        Returns:
            float: Önerilen pozisyon boyutu
        """
        metrics = self.calculate_risk_metrics()
        
        # Risk skoruna göre pozisyon boyutunu ayarla
        if metrics.risk_level == RiskLevel.CONSERVATIVE:
            multiplier = 0.5
        elif metrics.risk_level == RiskLevel.AGGRESSIVE:
            multiplier = 1.5
        else:
            multiplier = 1.0
        
        # Win rate'e göre ek ayar
        if metrics.win_rate > 60:
            multiplier *= 1.2
        elif metrics.win_rate < 40:
            multiplier *= 0.8
        
        return capital * base_allocation * multiplier
    
    def get_stop_loss_recommendation(self, base_stop: float = 5.0) -> float:
        """
        Önerilen stop-loss yüzdesini hesaplar.
        
        Args:
            base_stop: Temel stop-loss yüzdesi (varsayılan %5)
        
        Returns:
            float: Önerilen stop-loss yüzdesi
        """
        metrics = self.calculate_risk_metrics()
        
        # Konservatif = daha sıkı stop
        if metrics.risk_level == RiskLevel.CONSERVATIVE:
            return base_stop * 0.7
        elif metrics.risk_level == RiskLevel.AGGRESSIVE:
            return base_stop * 1.3
        return base_stop
    
    def get_fuzzy_input(self) -> float:
        """
        Bulanık mantık sistemi için risk toleransı girdisini döndürür.
        
        Returns:
            float: 0-100 arası risk toleransı değeri
        """
        return self.get_risk_tolerance()
    
    def get_detailed_report(self) -> Dict:
        """
        Detaylı risk profili raporu döndürür.
        """
        metrics = self.calculate_risk_metrics()
        
        return {
            'risk_profile': {
                'score': round(metrics.risk_score, 1),
                'level': metrics.risk_level.value,
                'description': self._get_risk_description(metrics.risk_level)
            },
            'performance': {
                'win_rate': round(metrics.win_rate, 1),
                'profit_factor': round(metrics.profit_factor, 2),
                'avg_win_loss_ratio': round(metrics.average_win_loss_ratio, 2)
            },
            'risk_metrics': {
                'max_drawdown': round(metrics.max_drawdown, 1),
                'volatility': round(metrics.volatility_of_returns, 2),
                'largest_loss_ratio': round(metrics.largest_loss_ratio, 1)
            },
            'behavior': {
                'trade_frequency': round(metrics.trade_frequency, 2),
                'avg_hold_time_hours': round(metrics.average_hold_time, 1),
                'max_consecutive_losses': metrics.consecutive_losses_tolerance
            },
            'recommendations': {
                'position_size_multiplier': self._get_position_multiplier(metrics),
                'stop_loss_adjustment': self._get_stop_adjustment(metrics),
                'suggested_leverage': self._get_leverage_suggestion(metrics)
            },
            'calculated_at': datetime.now().isoformat()
        }
    
    def _get_risk_description(self, level: RiskLevel) -> str:
        """Risk seviyesi açıklaması."""
        descriptions = {
            RiskLevel.CONSERVATIVE: "Konservatif - Düşük riskli stratejileri tercih edersiniz. Sermaye koruması önceliklidir.",
            RiskLevel.MODERATE: "Dengeli - Risk ve getiri arasında denge kurarsınız. Çoğu strateji uygundur.",
            RiskLevel.AGGRESSIVE: "Agresif - Yüksek getiri için yüksek risk almaya hazırsınız. Volatil piyasalarda aktifsiniz."
        }
        return descriptions.get(level, "Belirsiz")
    
    def _get_position_multiplier(self, metrics: RiskMetrics) -> str:
        """Pozisyon boyutu çarpanı önerisi."""
        if metrics.risk_score < 35:
            return "0.5x (Küçük pozisyonlar)"
        elif metrics.risk_score > 65:
            return "1.5x (Büyük pozisyonlar)"
        return "1.0x (Standart)"
    
    def _get_stop_adjustment(self, metrics: RiskMetrics) -> str:
        """Stop-loss ayarlama önerisi."""
        if metrics.risk_score < 35:
            return "-30% (Sıkı stop-loss)"
        elif metrics.risk_score > 65:
            return "+30% (Geniş stop-loss)"
        return "Standart"
    
    def _get_leverage_suggestion(self, metrics: RiskMetrics) -> str:
        """Kaldıraç önerisi."""
        if metrics.risk_score < 35:
            return "1x veya yok"
        elif metrics.risk_score > 65:
            return "3x-5x"
        return "2x"


def get_risk_profile(user_id: str = None) -> PersonalRiskProfile:
    """Risk profili instance'ı döndürür."""
    return PersonalRiskProfile(user_id)


if __name__ == "__main__":
    # Test
    print("Kişisel Risk Profili Testi")
    print("=" * 50)
    
    profile = get_risk_profile()
    
    # Risk toleransı
    tolerance = profile.get_risk_tolerance()
    level = profile.get_risk_level()
    
    print(f"\nRisk Toleransı: {tolerance:.1f}/100")
    print(f"Risk Seviyesi: {level.value}")
    
    # Detaylı rapor
    report = profile.get_detailed_report()
    
    print(f"\nRisk Profili:")
    print(f"  Skor: {report['risk_profile']['score']}")
    print(f"  Açıklama: {report['risk_profile']['description']}")
    
    print(f"\nÖneriler:")
    print(f"  Pozisyon: {report['recommendations']['position_size_multiplier']}")
    print(f"  Stop-Loss: {report['recommendations']['stop_loss_adjustment']}")
    print(f"  Kaldıraç: {report['recommendations']['suggested_leverage']}")
