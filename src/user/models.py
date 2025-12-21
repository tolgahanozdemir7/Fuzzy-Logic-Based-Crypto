"""
Veri Modelleri

Bu modül, kullanıcı, trade ve portföy için veri modellerini içerir.
Dataclass'lar kullanılarak tip güvenliği sağlanır.
"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional, List, Dict
from enum import Enum
import json


class TradeType(Enum):
    """Trade türleri."""
    BUY = "buy"
    SELL = "sell"


class TradeStatus(Enum):
    """Trade durumları."""
    OPEN = "open"
    CLOSED = "closed"
    CANCELLED = "cancelled"


class RiskLevel(Enum):
    """Risk seviyeleri."""
    CONSERVATIVE = "conservative"
    MODERATE = "moderate"
    AGGRESSIVE = "aggressive"


@dataclass
class Trade:
    """
    Tek bir trade işlemini temsil eder.
    
    Attributes:
        id: Benzersiz trade ID
        coin: Kripto para birimi
        type: Al/Sat
        entry_price: Giriş fiyatı
        quantity: Miktar
        timestamp: İşlem zamanı
        exit_price: Çıkış fiyatı (opsiyonel)
        exit_timestamp: Çıkış zamanı (opsiyonel)
        pnl: Kâr/zarar (opsiyonel)
        pnl_percentage: Kâr/zarar yüzdesi (opsiyonel)
        status: Trade durumu
        notes: Notlar
        signal_score: Sistem tarafından verilen sinyal skoru
        actual_outcome: Gerçekleşen sonuç (-1: kayıp, 0: nötr, 1: kazanç)
    """
    id: str
    coin: str
    type: TradeType
    entry_price: float
    quantity: float
    timestamp: datetime
    exit_price: Optional[float] = None
    exit_timestamp: Optional[datetime] = None
    pnl: Optional[float] = None
    pnl_percentage: Optional[float] = None
    status: TradeStatus = TradeStatus.OPEN
    notes: str = ""
    signal_score: Optional[float] = None
    actual_outcome: Optional[int] = None
    
    def close(self, exit_price: float, exit_timestamp: datetime = None):
        """Trade'i kapatır ve PnL hesaplar."""
        self.exit_price = exit_price
        self.exit_timestamp = exit_timestamp or datetime.now()
        self.status = TradeStatus.CLOSED
        
        # PnL hesapla
        if self.type == TradeType.BUY:
            self.pnl = (exit_price - self.entry_price) * self.quantity
            self.pnl_percentage = ((exit_price / self.entry_price) - 1) * 100
        else:  # SELL (short)
            self.pnl = (self.entry_price - exit_price) * self.quantity
            self.pnl_percentage = ((self.entry_price / exit_price) - 1) * 100
        
        # Sonucu belirle
        if self.pnl > 0:
            self.actual_outcome = 1
        elif self.pnl < 0:
            self.actual_outcome = -1
        else:
            self.actual_outcome = 0
    
    def to_dict(self) -> dict:
        """Trade'i dict'e dönüştürür."""
        return {
            'id': self.id,
            'coin': self.coin,
            'type': self.type.value,
            'entry_price': self.entry_price,
            'quantity': self.quantity,
            'timestamp': self.timestamp.isoformat(),
            'exit_price': self.exit_price,
            'exit_timestamp': self.exit_timestamp.isoformat() if self.exit_timestamp else None,
            'pnl': self.pnl,
            'pnl_percentage': self.pnl_percentage,
            'status': self.status.value,
            'notes': self.notes,
            'signal_score': self.signal_score,
            'actual_outcome': self.actual_outcome
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> 'Trade':
        """Dict'ten Trade oluşturur."""
        return cls(
            id=data['id'],
            coin=data['coin'],
            type=TradeType(data['type']),
            entry_price=data['entry_price'],
            quantity=data['quantity'],
            timestamp=datetime.fromisoformat(data['timestamp']),
            exit_price=data.get('exit_price'),
            exit_timestamp=datetime.fromisoformat(data['exit_timestamp']) if data.get('exit_timestamp') else None,
            pnl=data.get('pnl'),
            pnl_percentage=data.get('pnl_percentage'),
            status=TradeStatus(data.get('status', 'open')),
            notes=data.get('notes', ''),
            signal_score=data.get('signal_score'),
            actual_outcome=data.get('actual_outcome')
        )


@dataclass
class Position:
    """
    Açık pozisyonu temsil eder.
    
    Attributes:
        coin: Kripto para birimi
        quantity: Toplam miktar
        average_entry_price: Ortalama giriş fiyatı
        current_price: Güncel fiyat
        unrealized_pnl: Gerçekleşmemiş kâr/zarar
        trades: Bu pozisyonu oluşturan trade'ler
    """
    coin: str
    quantity: float = 0.0
    average_entry_price: float = 0.0
    current_price: float = 0.0
    unrealized_pnl: float = 0.0
    unrealized_pnl_percentage: float = 0.0
    trades: List[str] = field(default_factory=list)  # Trade ID'leri
    
    def update_price(self, current_price: float):
        """Güncel fiyatı günceller ve PnL hesaplar."""
        self.current_price = current_price
        if self.average_entry_price > 0 and self.quantity > 0:
            self.unrealized_pnl = (current_price - self.average_entry_price) * self.quantity
            self.unrealized_pnl_percentage = ((current_price / self.average_entry_price) - 1) * 100
    
    def add_trade(self, trade: Trade):
        """Pozisyona trade ekler."""
        if trade.type == TradeType.BUY:
            total_cost = (self.average_entry_price * self.quantity) + (trade.entry_price * trade.quantity)
            self.quantity += trade.quantity
            if self.quantity > 0:
                self.average_entry_price = total_cost / self.quantity
        else:  # SELL
            self.quantity -= trade.quantity
        
        self.trades.append(trade.id)
    
    @property
    def value(self) -> float:
        """Pozisyonun güncel değeri."""
        return self.quantity * self.current_price
    
    @property
    def cost_basis(self) -> float:
        """Pozisyonun maliyet değeri."""
        return self.quantity * self.average_entry_price


@dataclass
class UserProfile:
    """
    Kullanıcı profilini temsil eder.
    
    Attributes:
        id: Kullanıcı ID
        name: Kullanıcı adı
        risk_level: Risk seviyesi tercihi
        created_at: Oluşturulma tarihi
        settings: Kullanıcı ayarları
    """
    id: str
    name: str
    risk_level: RiskLevel = RiskLevel.MODERATE
    created_at: datetime = field(default_factory=datetime.now)
    settings: Dict = field(default_factory=dict)
    
    def to_dict(self) -> dict:
        return {
            'id': self.id,
            'name': self.name,
            'risk_level': self.risk_level.value,
            'created_at': self.created_at.isoformat(),
            'settings': self.settings
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> 'UserProfile':
        return cls(
            id=data['id'],
            name=data['name'],
            risk_level=RiskLevel(data.get('risk_level', 'moderate')),
            created_at=datetime.fromisoformat(data['created_at']) if data.get('created_at') else datetime.now(),
            settings=data.get('settings', {})
        )


@dataclass
class TradeStatistics:
    """
    Trade istatistiklerini içerir.
    
    Kullanıcının geçmiş performansını analiz etmek için kullanılır.
    """
    total_trades: int = 0
    winning_trades: int = 0
    losing_trades: int = 0
    neutral_trades: int = 0
    total_pnl: float = 0.0
    total_pnl_percentage: float = 0.0
    win_rate: float = 0.0
    average_win: float = 0.0
    average_loss: float = 0.0
    largest_win: float = 0.0
    largest_loss: float = 0.0
    profit_factor: float = 0.0
    current_streak: int = 0  # Pozitif = kazanma, Negatif = kaybetme serisi
    max_drawdown: float = 0.0
    sharpe_ratio: float = 0.0
    
    def calculate_from_trades(self, trades: List[Trade]):
        """Trade listesinden istatistikleri hesaplar."""
        closed_trades = [t for t in trades if t.status == TradeStatus.CLOSED]
        
        if not closed_trades:
            return
        
        self.total_trades = len(closed_trades)
        
        wins = [t for t in closed_trades if t.pnl and t.pnl > 0]
        losses = [t for t in closed_trades if t.pnl and t.pnl < 0]
        
        self.winning_trades = len(wins)
        self.losing_trades = len(losses)
        self.neutral_trades = self.total_trades - self.winning_trades - self.losing_trades
        
        # PnL hesapları
        self.total_pnl = sum(t.pnl or 0 for t in closed_trades)
        
        if self.total_trades > 0:
            self.win_rate = (self.winning_trades / self.total_trades) * 100
        
        if wins:
            self.average_win = sum(t.pnl for t in wins) / len(wins)
            self.largest_win = max(t.pnl for t in wins)
        
        if losses:
            self.average_loss = sum(t.pnl for t in losses) / len(losses)
            self.largest_loss = min(t.pnl for t in losses)
        
        # Profit Factor
        total_wins = sum(t.pnl for t in wins) if wins else 0
        total_losses = abs(sum(t.pnl for t in losses)) if losses else 0
        if total_losses > 0:
            self.profit_factor = total_wins / total_losses
        
        # Current streak
        if closed_trades:
            sorted_trades = sorted(closed_trades, key=lambda t: t.exit_timestamp or t.timestamp)
            streak = 0
            for trade in reversed(sorted_trades):
                if trade.actual_outcome == 1:
                    if streak >= 0:
                        streak += 1
                    else:
                        break
                elif trade.actual_outcome == -1:
                    if streak <= 0:
                        streak -= 1
                    else:
                        break
            self.current_streak = streak


@dataclass
class MarketContext:
    """
    Piyasa bağlamını temsil eder.
    
    Bulanık mantık sistemi için piyasa durumu bilgisi sağlar.
    """
    coin: str
    current_price: float
    price_change_24h: float
    volume_24h: float
    market_cap: float
    rsi: float
    volatility: float
    trend: float  # -100 to +100
    macd_signal: float
    bollinger_position: float
    sentiment: float
    panic_level: float
    fear_greed_index: float = 50.0
    timestamp: datetime = field(default_factory=datetime.now)
    
    def to_dict(self) -> dict:
        return {
            'coin': self.coin,
            'current_price': self.current_price,
            'price_change_24h': self.price_change_24h,
            'volume_24h': self.volume_24h,
            'market_cap': self.market_cap,
            'rsi': self.rsi,
            'volatility': self.volatility,
            'trend': self.trend,
            'macd_signal': self.macd_signal,
            'bollinger_position': self.bollinger_position,
            'sentiment': self.sentiment,
            'panic_level': self.panic_level,
            'fear_greed_index': self.fear_greed_index,
            'timestamp': self.timestamp.isoformat()
        }


if __name__ == "__main__":
    # Test
    import uuid
    
    # Trade oluştur
    trade = Trade(
        id=str(uuid.uuid4()),
        coin="bitcoin",
        type=TradeType.BUY,
        entry_price=45000,
        quantity=0.1,
        timestamp=datetime.now(),
        signal_score=75.5
    )
    
    print(f"Trade oluşturuldu: {trade.coin} - {trade.type.value}")
    print(f"Entry: ${trade.entry_price}, Qty: {trade.quantity}")
    
    # Trade'i kapat
    trade.close(exit_price=47000)
    print(f"\nTrade kapatıldı:")
    print(f"Exit: ${trade.exit_price}")
    print(f"PnL: ${trade.pnl:.2f} ({trade.pnl_percentage:+.2f}%)")
    print(f"Outcome: {'Kazanç' if trade.actual_outcome == 1 else 'Kayıp'}")
