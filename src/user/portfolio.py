"""
Portföy Yönetimi

Bu modül, kullanıcının kripto para portföyünü yönetir.
Pozisyonları takip eder, trade'leri kaydeder ve portföy durumunu hesaplar.
"""

import uuid
from datetime import datetime
from typing import List, Dict, Optional
from dataclasses import dataclass, field

from .models import Trade, TradeType, TradeStatus, Position, UserProfile, TradeStatistics
from .database import get_database


class Portfolio:
    """
    Kullanıcı portföyünü yönetir.
    
    Özellikler:
        - Pozisyon takibi
        - Trade geçmişi
        - Kâr/zarar hesaplama
        - Exposure analizi
    """
    
    def __init__(self, user_id: str = None):
        """
        Portföyü başlatır.
        
        Args:
            user_id: Kullanıcı ID. None ise varsayılan kullanıcı kullanılır.
        """
        self.db = get_database()
        
        if user_id is None:
            user = self.db.get_or_create_default_user()
            self.user_id = user.id
        else:
            self.user_id = user_id
        
        self.positions: Dict[str, Position] = {}
        self._load_positions()
    
    def _load_positions(self):
        """Açık pozisyonları yükler."""
        open_trades = self.db.get_open_trades(self.user_id)
        
        for trade in open_trades:
            if trade.coin not in self.positions:
                self.positions[trade.coin] = Position(coin=trade.coin)
            self.positions[trade.coin].add_trade(trade)
    
    # ==================== TRADE METHODS ====================
    
    def open_trade(self, coin: str, trade_type: TradeType, 
                   entry_price: float, quantity: float,
                   signal_score: float = None, notes: str = "") -> Trade:
        """
        Yeni trade açar.
        
        Args:
            coin: Kripto para birimi
            trade_type: AL veya SAT
            entry_price: Giriş fiyatı
            quantity: Miktar
            signal_score: Sistem sinyal skoru
            notes: Notlar
        
        Returns:
            Trade: Oluşturulan trade
        """
        trade = Trade(
            id=str(uuid.uuid4()),
            coin=coin.lower(),
            type=trade_type,
            entry_price=entry_price,
            quantity=quantity,
            timestamp=datetime.now(),
            signal_score=signal_score,
            notes=notes
        )
        
        # Veritabanına kaydet
        self.db.save_trade(trade, self.user_id)
        
        # Pozisyonu güncelle
        if coin not in self.positions:
            self.positions[coin] = Position(coin=coin)
        self.positions[coin].add_trade(trade)
        
        return trade
    
    def close_trade(self, trade_id: str, exit_price: float) -> Optional[Trade]:
        """
        Trade'i kapatır.
        
        Args:
            trade_id: Trade ID
            exit_price: Çıkış fiyatı
        
        Returns:
            Trade: Kapatılan trade veya None
        """
        trade = self.db.get_trade(trade_id)
        
        if trade is None or trade.status != TradeStatus.OPEN:
            return None
        
        # Trade'i kapat
        trade.close(exit_price)
        
        # Veritabanını güncelle
        self.db.save_trade(trade, self.user_id)
        
        # Pozisyonu güncelle
        if trade.coin in self.positions:
            pos = self.positions[trade.coin]
            if trade.type == TradeType.BUY:
                pos.quantity -= trade.quantity
            else:
                pos.quantity += trade.quantity
            
            if pos.quantity <= 0:
                del self.positions[trade.coin]
        
        return trade
    
    def close_all_trades(self, coin: str, current_price: float) -> List[Trade]:
        """
        Belirli bir coin'in tüm açık trade'lerini kapatır.
        
        Returns:
            List[Trade]: Kapatılan trade'ler
        """
        open_trades = self.db.get_open_trades(self.user_id, coin=coin)
        closed_trades = []
        
        for trade in open_trades:
            closed = self.close_trade(trade.id, current_price)
            if closed:
                closed_trades.append(closed)
        
        return closed_trades
    
    # ==================== POSITION METHODS ====================
    
    def get_position(self, coin: str) -> Optional[Position]:
        """Belirli bir coin pozisyonunu getirir."""
        return self.positions.get(coin.lower())
    
    def get_all_positions(self) -> Dict[str, Position]:
        """Tüm pozisyonları getirir."""
        return self.positions
    
    def update_positions_price(self, prices: Dict[str, float]):
        """
        Pozisyon fiyatlarını günceller.
        
        Args:
            prices: {coin: price} formatında fiyat dict'i
        """
        for coin, price in prices.items():
            if coin.lower() in self.positions:
                self.positions[coin.lower()].update_price(price)
    
    def get_total_exposure(self) -> float:
        """Toplam pozisyon değerini (exposure) hesaplar."""
        return sum(pos.value for pos in self.positions.values())
    
    def get_exposure_by_coin(self) -> Dict[str, float]:
        """Coin bazlı exposure dağılımı."""
        total = self.get_total_exposure()
        if total == 0:
            return {}
        
        return {
            coin: (pos.value / total) * 100
            for coin, pos in self.positions.items()
        }
    
    # ==================== PROFIT/LOSS METHODS ====================
    
    def get_unrealized_pnl(self) -> float:
        """Toplam gerçekleşmemiş kâr/zarar."""
        return sum(pos.unrealized_pnl for pos in self.positions.values())
    
    def get_realized_pnl(self, days: int = None) -> float:
        """
        Gerçekleşmiş kâr/zarar.
        
        Args:
            days: Son N gün için. None = tümü
        """
        trades = self.db.get_user_trades(self.user_id, status=TradeStatus.CLOSED)
        
        if days:
            cutoff = datetime.now().timestamp() - (days * 24 * 60 * 60)
            trades = [t for t in trades if t.exit_timestamp and t.exit_timestamp.timestamp() > cutoff]
        
        return sum(t.pnl or 0 for t in trades)
    
    def get_total_pnl(self) -> float:
        """Toplam kâr/zarar (gerçekleşmiş + gerçekleşmemiş)."""
        return self.get_realized_pnl() + self.get_unrealized_pnl()
    
    # ==================== STATISTICS METHODS ====================
    
    def get_statistics(self, coin: str = None) -> TradeStatistics:
        """Trade istatistiklerini hesaplar."""
        trades = self.db.get_user_trades(self.user_id, coin=coin, limit=1000)
        
        stats = TradeStatistics()
        stats.calculate_from_trades(trades)
        
        return stats
    
    def get_current_streak(self) -> int:
        """Mevcut kazanma/kaybetme serisini döndürür."""
        stats = self.get_statistics()
        return stats.current_streak
    
    def get_win_rate(self, coin: str = None) -> float:
        """Kazanma oranını hesaplar."""
        stats = self.get_statistics(coin)
        return stats.win_rate
    
    # ==================== EXPOSURE ANALYSIS ====================
    
    def get_exposure_level(self, total_capital: float = None) -> str:
        """
        Exposure seviyesini belirler.
        
        Returns:
            str: 'none', 'low', 'medium', 'high', 'overexposed'
        """
        exposure = self.get_total_exposure()
        
        if total_capital:
            ratio = exposure / total_capital
        else:
            # Varsayılan olarak pozisyon sayısına göre
            ratio = len(self.positions) / 10
        
        if ratio == 0:
            return 'none'
        elif ratio < 0.2:
            return 'low'
        elif ratio < 0.5:
            return 'medium'
        elif ratio < 0.8:
            return 'high'
        else:
            return 'overexposed'
    
    def get_exposure_score(self, total_capital: float = None) -> float:
        """
        Exposure skorunu 0-100 arasında döndürür.
        
        Bulanık mantık sistemi için kullanılır.
        """
        levels = {
            'none': 0,
            'low': 25,
            'medium': 50,
            'high': 75,
            'overexposed': 100
        }
        return levels.get(self.get_exposure_level(total_capital), 50)
    
    # ==================== SUMMARY METHODS ====================
    
    def get_summary(self) -> Dict:
        """Portföy özetini döndürür."""
        stats = self.get_statistics()
        
        return {
            'positions': {
                'count': len(self.positions),
                'coins': list(self.positions.keys()),
                'total_value': self.get_total_exposure()
            },
            'pnl': {
                'unrealized': self.get_unrealized_pnl(),
                'realized': self.get_realized_pnl(),
                'total': self.get_total_pnl()
            },
            'statistics': {
                'total_trades': stats.total_trades,
                'win_rate': stats.win_rate,
                'profit_factor': stats.profit_factor,
                'current_streak': stats.current_streak
            },
            'exposure': {
                'level': self.get_exposure_level(),
                'score': self.get_exposure_score()
            }
        }
    
    def get_fuzzy_inputs(self) -> Dict:
        """
        Bulanık mantık sistemi için portföy girdilerini döndürür.
        
        Returns:
            dict: portfolio_exposure, trade_streak değerleri
        """
        stats = self.get_statistics()
        
        return {
            'portfolio_exposure': self.get_exposure_score(),
            'trade_streak': max(min(stats.current_streak, 5), -5),  # -5 ile +5 arası
            'win_rate': stats.win_rate
        }


class PortfolioManager:
    """
    Çoklu kullanıcı portföy yöneticisi.
    
    Singleton pattern ile uygulama genelinde tek instance.
    """
    
    _instance = None
    _portfolios: Dict[str, Portfolio] = {}
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def get_portfolio(self, user_id: str = None) -> Portfolio:
        """Kullanıcı portföyünü getirir veya oluşturur."""
        if user_id is None:
            db = get_database()
            user = db.get_or_create_default_user()
            user_id = user.id
        
        if user_id not in self._portfolios:
            self._portfolios[user_id] = Portfolio(user_id)
        
        return self._portfolios[user_id]


def get_portfolio(user_id: str = None) -> Portfolio:
    """Kullanıcı portföyünü döndürür."""
    return PortfolioManager().get_portfolio(user_id)


if __name__ == "__main__":
    # Test
    print("Portföy Yönetimi Testi")
    print("=" * 50)
    
    portfolio = get_portfolio()
    
    # Trade aç
    trade = portfolio.open_trade(
        coin="bitcoin",
        trade_type=TradeType.BUY,
        entry_price=45000,
        quantity=0.1,
        signal_score=75.5,
        notes="Test trade"
    )
    
    print(f"\nTrade açıldı:")
    print(f"  Coin: {trade.coin}")
    print(f"  Fiyat: ${trade.entry_price}")
    print(f"  Miktar: {trade.quantity}")
    
    # Pozisyonu güncelle
    portfolio.update_positions_price({'bitcoin': 47000})
    
    # Özet al
    summary = portfolio.get_summary()
    print(f"\nPortföy Özeti:")
    print(f"  Açık Pozisyon: {summary['positions']['count']}")
    print(f"  Toplam Değer: ${summary['positions']['total_value']:,.2f}")
    print(f"  Gerçekleşmemiş PnL: ${summary['pnl']['unrealized']:,.2f}")
    
    # Trade kapat
    closed = portfolio.close_trade(trade.id, 47000)
    print(f"\nTrade kapatıldı:")
    print(f"  PnL: ${closed.pnl:,.2f} ({closed.pnl_percentage:+.2f}%)")
    
    # Bulanık mantık girdileri
    fuzzy_inputs = portfolio.get_fuzzy_inputs()
    print(f"\nBulanık Mantık Girdileri:")
    for key, value in fuzzy_inputs.items():
        print(f"  {key}: {value}")
