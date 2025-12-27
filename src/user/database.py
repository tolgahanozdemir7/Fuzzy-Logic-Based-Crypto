"""
SQLite Veritabanı Yönetimi

Bu modül, kullanıcı verileri, trade geçmişi ve portföy bilgilerini
SQLite veritabanında saklar ve yönetir.

Tablolar:
    - users: Kullanıcı profilleri
    - trades: Trade geçmişi
    - settings: Uygulama ayarları
"""

import sqlite3
import json
import os
from datetime import datetime
from typing import List, Optional, Dict
from contextlib import contextmanager
import uuid

from .models import Trade, TradeType, TradeStatus, UserProfile, RiskLevel


class Database:
    """
    SQLite veritabanı yönetici sınıfı.
    
    Singleton pattern kullanır - tüm uygulama boyunca tek bir instance.
    """
    
    _instance = None
    
    def __new__(cls, db_path: str = None):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance
    
    def __init__(self, db_path: str = None):
        if self._initialized:
            return
        
        if db_path is None:
            # Varsayılan veritabanı yolu
            project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
            data_dir = os.path.join(project_root, 'data')
            os.makedirs(data_dir, exist_ok=True)
            db_path = os.path.join(data_dir, 'user_data.db')
        
        self.db_path = db_path
        self._create_tables()
        self._initialized = True
    
    @contextmanager
    def get_connection(self) -> sqlite3.Connection:
        """Context manager ile güvenli bağlantı yönetimi."""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        try:
            yield conn
            conn.commit()
        except Exception as e:
            conn.rollback()
            raise e
        finally:
            conn.close()
    
    def _create_tables(self) -> None:
        """Veritabanı tablolarını oluşturur."""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            
            # Users tablosu
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS users (
                    id TEXT PRIMARY KEY,
                    name TEXT NOT NULL,
                    risk_level TEXT DEFAULT 'moderate',
                    created_at TEXT NOT NULL,
                    settings TEXT DEFAULT '{}'
                )
            ''')
            
            # Trades tablosu
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS trades (
                    id TEXT PRIMARY KEY,
                    user_id TEXT NOT NULL,
                    coin TEXT NOT NULL,
                    type TEXT NOT NULL,
                    entry_price REAL NOT NULL,
                    quantity REAL NOT NULL,
                    timestamp TEXT NOT NULL,
                    exit_price REAL,
                    exit_timestamp TEXT,
                    pnl REAL,
                    pnl_percentage REAL,
                    status TEXT DEFAULT 'open',
                    notes TEXT DEFAULT '',
                    signal_score REAL,
                    actual_outcome INTEGER,
                    FOREIGN KEY (user_id) REFERENCES users (id)
                )
            ''')
            
            # Settings tablosu
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS settings (
                    key TEXT PRIMARY KEY,
                    value TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                )
            ''')
            
            # Market snapshots tablosu (analiz için)
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS market_snapshots (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    coin TEXT NOT NULL,
                    timestamp TEXT NOT NULL,
                    price REAL,
                    rsi REAL,
                    volatility REAL,
                    sentiment REAL,
                    panic_level REAL,
                    decision TEXT,
                    decision_score REAL,
                    risk_score REAL
                )
            ''')
            
            # İndeksler
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_trades_user ON trades(user_id)')
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_trades_coin ON trades(coin)')
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_trades_timestamp ON trades(timestamp)')
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_snapshots_coin ON market_snapshots(coin)')
    
    # ==================== USER METHODS ====================
    
    def create_user(self, name: str, risk_level: RiskLevel = RiskLevel.MODERATE) -> UserProfile:
        """Yeni kullanıcı oluşturur."""
        user = UserProfile(
            id=str(uuid.uuid4()),
            name=name,
            risk_level=risk_level,
            created_at=datetime.now()
        )
        
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO users (id, name, risk_level, created_at, settings)
                VALUES (?, ?, ?, ?, ?)
            ''', (
                user.id,
                user.name,
                user.risk_level.value,
                user.created_at.isoformat(),
                json.dumps(user.settings)
            ))
        
        return user
    
    def get_user(self, user_id: str) -> Optional[UserProfile]:
        """Kullanıcıyı ID ile getirir."""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('SELECT * FROM users WHERE id = ?', (user_id,))
            row = cursor.fetchone()
            
            if row:
                return UserProfile(
                    id=row['id'],
                    name=row['name'],
                    risk_level=RiskLevel(row['risk_level']),
                    created_at=datetime.fromisoformat(row['created_at']),
                    settings=json.loads(row['settings'])
                )
        return None
    
    def get_all_users(self) -> List[UserProfile]:
        """Tüm kullanıcıları getirir."""
        users = []
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('SELECT * FROM users ORDER BY created_at DESC')
            
            for row in cursor.fetchall():
                users.append(UserProfile(
                    id=row['id'],
                    name=row['name'],
                    risk_level=RiskLevel(row['risk_level']),
                    created_at=datetime.fromisoformat(row['created_at']),
                    settings=json.loads(row['settings'])
                ))
        return users
    
    def get_or_create_default_user(self) -> UserProfile:
        """Varsayılan kullanıcıyı getirir veya oluşturur."""
        users = self.get_all_users()
        if users:
            return users[0]
        return self.create_user("Varsayılan Kullanıcı", RiskLevel.MODERATE)
    
    def update_user(self, user: UserProfile):
        """Kullanıcıyı günceller."""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                UPDATE users 
                SET name = ?, risk_level = ?, settings = ?
                WHERE id = ?
            ''', (
                user.name,
                user.risk_level.value,
                json.dumps(user.settings),
                user.id
            ))
    
    # ==================== TRADE METHODS ====================
    
    def save_trade(self, trade: Trade, user_id: str):
        """Trade kaydeder."""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                INSERT OR REPLACE INTO trades 
                (id, user_id, coin, type, entry_price, quantity, timestamp,
                 exit_price, exit_timestamp, pnl, pnl_percentage, status,
                 notes, signal_score, actual_outcome)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                trade.id,
                user_id,
                trade.coin,
                trade.type.value,
                trade.entry_price,
                trade.quantity,
                trade.timestamp.isoformat(),
                trade.exit_price,
                trade.exit_timestamp.isoformat() if trade.exit_timestamp else None,
                trade.pnl,
                trade.pnl_percentage,
                trade.status.value,
                trade.notes,
                trade.signal_score,
                trade.actual_outcome
            ))
    
    def get_trade(self, trade_id: str) -> Optional[Trade]:
        """Trade'i ID ile getirir."""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('SELECT * FROM trades WHERE id = ?', (trade_id,))
            row = cursor.fetchone()
            
            if row:
                return self._row_to_trade(row)
        return None
    
    def get_user_trades(self, user_id: str, 
                         coin: str = None,
                         status: TradeStatus = None,
                         limit: int = 100) -> List[Trade]:
        """Kullanıcının trade'lerini getirir."""
        trades = []
        
        query = 'SELECT * FROM trades WHERE user_id = ?'
        params = [user_id]
        
        if coin:
            query += ' AND coin = ?'
            params.append(coin)
        
        if status:
            query += ' AND status = ?'
            params.append(status.value)
        
        query += ' ORDER BY timestamp DESC LIMIT ?'
        params.append(limit)
        
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(query, params)
            
            for row in cursor.fetchall():
                trades.append(self._row_to_trade(row))
        
        return trades
    
    def get_open_trades(self, user_id: str, coin: str = None) -> List[Trade]:
        """Açık trade'leri getirir."""
        return self.get_user_trades(user_id, coin=coin, status=TradeStatus.OPEN)
    
    def _row_to_trade(self, row) -> Trade:
        """Veritabanı satırını Trade objesine dönüştürür."""
        return Trade(
            id=row['id'],
            coin=row['coin'],
            type=TradeType(row['type']),
            entry_price=row['entry_price'],
            quantity=row['quantity'],
            timestamp=datetime.fromisoformat(row['timestamp']),
            exit_price=row['exit_price'],
            exit_timestamp=datetime.fromisoformat(row['exit_timestamp']) if row['exit_timestamp'] else None,
            pnl=row['pnl'],
            pnl_percentage=row['pnl_percentage'],
            status=TradeStatus(row['status']),
            notes=row['notes'] or '',
            signal_score=row['signal_score'],
            actual_outcome=row['actual_outcome']
        )
    
    # ==================== MARKET SNAPSHOT METHODS ====================
    
    def save_market_snapshot(self, coin: str, data: dict):
        """Piyasa anlık görüntüsünü kaydeder."""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO market_snapshots 
                (coin, timestamp, price, rsi, volatility, sentiment, 
                 panic_level, decision, decision_score, risk_score)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                coin,
                datetime.now().isoformat(),
                data.get('price'),
                data.get('rsi'),
                data.get('volatility'),
                data.get('sentiment'),
                data.get('panic_level'),
                data.get('decision'),
                data.get('decision_score'),
                data.get('risk_score')
            ))
    
    def get_market_history(self, coin: str, days: int = 7) -> List[Dict]:
        """Piyasa geçmişini getirir."""
        history = []
        cutoff = datetime.now().isoformat()[:10]  # Basit tarih karşılaştırma
        
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT * FROM market_snapshots 
                WHERE coin = ? 
                ORDER BY timestamp DESC 
                LIMIT ?
            ''', (coin, days * 24))  # Saatlik snapshot varsayımı
            
            for row in cursor.fetchall():
                history.append(dict(row))
        
        return history
    
    # ==================== SETTINGS METHODS ====================
    
    def set_setting(self, key: str, value: str):
        """Ayar kaydeder."""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                INSERT OR REPLACE INTO settings (key, value, updated_at)
                VALUES (?, ?, ?)
            ''', (key, value, datetime.now().isoformat()))
    
    def get_setting(self, key: str, default: str = None) -> Optional[str]:
        """Ayar getirir."""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('SELECT value FROM settings WHERE key = ?', (key,))
            row = cursor.fetchone()
            return row['value'] if row else default
    
    # ==================== STATISTICS METHODS ====================
    
    def get_trade_statistics(self, user_id: str, coin: str = None) -> Dict:
        """Trade istatistiklerini hesaplar."""
        trades = self.get_user_trades(user_id, coin=coin, limit=1000)
        closed_trades = [t for t in trades if t.status == TradeStatus.CLOSED]
        
        if not closed_trades:
            return {
                'total_trades': 0,
                'winning_trades': 0,
                'losing_trades': 0,
                'win_rate': 0,
                'total_pnl': 0,
                'average_pnl': 0,
                'largest_win': 0,
                'largest_loss': 0
            }
        
        wins = [t for t in closed_trades if t.pnl and t.pnl > 0]
        losses = [t for t in closed_trades if t.pnl and t.pnl < 0]
        
        return {
            'total_trades': len(closed_trades),
            'winning_trades': len(wins),
            'losing_trades': len(losses),
            'win_rate': (len(wins) / len(closed_trades)) * 100 if closed_trades else 0,
            'total_pnl': sum(t.pnl or 0 for t in closed_trades),
            'average_pnl': sum(t.pnl or 0 for t in closed_trades) / len(closed_trades),
            'largest_win': max((t.pnl for t in wins), default=0),
            'largest_loss': min((t.pnl for t in losses), default=0)
        }


# Singleton instance
_db_instance = None

def get_database() -> Database:
    """Veritabanı singleton instance'ını döndürür."""
    global _db_instance
    if _db_instance is None:
        _db_instance = Database()
    return _db_instance


if __name__ == "__main__":
    # Test
    db = get_database()
    
    print("Veritabanı testi")
    print("=" * 50)
    
    # Kullanıcı oluştur
    user = db.get_or_create_default_user()
    print(f"Kullanıcı: {user.name} (ID: {user.id[:8]}...)")
    
    # Trade oluştur ve kaydet
    trade = Trade(
        id=str(uuid.uuid4()),
        coin="bitcoin",
        type=TradeType.BUY,
        entry_price=45000,
        quantity=0.1,
        timestamp=datetime.now(),
        signal_score=75.5
    )
    
    db.save_trade(trade, user.id)
    print(f"\nTrade kaydedildi: {trade.coin}")
    
    # Trade'leri getir
    trades = db.get_user_trades(user.id)
    print(f"Toplam trade sayısı: {len(trades)}")
    
    # İstatistikleri getir
    stats = db.get_trade_statistics(user.id)
    print(f"\nİstatistikler:")
    for key, value in stats.items():
        print(f"  {key}: {value}")
