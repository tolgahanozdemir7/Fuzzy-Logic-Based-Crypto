"""
User Module Tests

Tests for the src/user module including:
- Database operations
- Portfolio management
- Risk profile calculations
"""

import pytest
import os
import tempfile
from datetime import datetime
import uuid

# Import modules to test
from src.user.models import (
    Trade, TradeType, TradeStatus,
    UserProfile, RiskLevel
)
from src.user.database import Database, get_database
from src.user.portfolio import Portfolio
from src.user.risk_profile import PersonalRiskProfile


class TestUserModels:
    """Tests for user data models."""
    
    def test_trade_creation(self):
        """Test Trade model creation."""
        trade = Trade(
            id=str(uuid.uuid4()),
            coin="bitcoin",
            type=TradeType.BUY,
            entry_price=50000.0,
            quantity=0.1,
            timestamp=datetime.now()
        )
        
        assert trade.coin == "bitcoin"
        assert trade.type == TradeType.BUY
        assert trade.entry_price == 50000.0
        assert trade.quantity == 0.1
        assert trade.status == TradeStatus.OPEN
    
    def test_trade_pnl_calculation(self):
        """Test Trade P&L calculation."""
        trade = Trade(
            id=str(uuid.uuid4()),
            coin="bitcoin",
            type=TradeType.BUY,
            entry_price=50000.0,
            quantity=0.1,
            timestamp=datetime.now(),
            exit_price=55000.0,
            status=TradeStatus.CLOSED
        )
        
        assert trade.exit_price == 55000.0
    
    def test_user_profile_creation(self):
        """Test UserProfile model creation."""
        user = UserProfile(
            id=str(uuid.uuid4()),
            name="Test User",
            risk_level=RiskLevel.MODERATE,
            created_at=datetime.now()
        )
        
        assert user.name == "Test User"
        assert user.risk_level == RiskLevel.MODERATE
    
    def test_risk_levels(self):
        """Test RiskLevel enum values."""
        assert RiskLevel.CONSERVATIVE.value == "conservative"
        assert RiskLevel.MODERATE.value == "moderate"
        assert RiskLevel.AGGRESSIVE.value == "aggressive"
    
    def test_trade_types(self):
        """Test TradeType enum values."""
        assert TradeType.BUY.value == "buy"
        assert TradeType.SELL.value == "sell"


class TestDatabase:
    """Tests for Database operations."""
    
    @pytest.fixture
    def temp_db(self):
        """Create a temporary database for testing."""
        with tempfile.NamedTemporaryFile(suffix='.db', delete=False) as f:
            db_path = f.name
        
        # Reset singleton for testing
        Database._instance = None
        db = Database(db_path)
        
        yield db
        
        # Cleanup
        Database._instance = None
        if os.path.exists(db_path):
            os.remove(db_path)
    
    def test_database_creation(self, temp_db):
        """Test database tables are created."""
        assert temp_db.db_path is not None
        assert os.path.exists(temp_db.db_path)
    
    def test_create_user(self, temp_db):
        """Test user creation."""
        user = temp_db.create_user("Test User", RiskLevel.MODERATE)
        
        assert user.name == "Test User"
        assert user.risk_level == RiskLevel.MODERATE
        assert user.id is not None
    
    def test_get_user(self, temp_db):
        """Test user retrieval."""
        created = temp_db.create_user("Test User")
        retrieved = temp_db.get_user(created.id)
        
        assert retrieved is not None
        assert retrieved.id == created.id
        assert retrieved.name == created.name
    
    def test_get_all_users(self, temp_db):
        """Test getting all users."""
        temp_db.create_user("User 1")
        temp_db.create_user("User 2")
        
        users = temp_db.get_all_users()
        
        assert len(users) >= 2
    
    def test_save_trade(self, temp_db):
        """Test trade saving."""
        user = temp_db.create_user("Trader")
        
        trade = Trade(
            id=str(uuid.uuid4()),
            coin="bitcoin",
            type=TradeType.BUY,
            entry_price=50000.0,
            quantity=0.1,
            timestamp=datetime.now()
        )
        
        temp_db.save_trade(trade, user.id)
        
        trades = temp_db.get_user_trades(user.id)
        assert len(trades) == 1
        assert trades[0].coin == "bitcoin"
    
    def test_get_open_trades(self, temp_db):
        """Test getting open trades."""
        user = temp_db.create_user("Trader")
        
        open_trade = Trade(
            id=str(uuid.uuid4()),
            coin="bitcoin",
            type=TradeType.BUY,
            entry_price=50000.0,
            quantity=0.1,
            timestamp=datetime.now(),
            status=TradeStatus.OPEN
        )
        
        closed_trade = Trade(
            id=str(uuid.uuid4()),
            coin="ethereum",
            type=TradeType.SELL,
            entry_price=3000.0,
            quantity=1.0,
            timestamp=datetime.now(),
            status=TradeStatus.CLOSED
        )
        
        temp_db.save_trade(open_trade, user.id)
        temp_db.save_trade(closed_trade, user.id)
        
        open_trades = temp_db.get_open_trades(user.id)
        
        assert len(open_trades) == 1
        assert open_trades[0].status == TradeStatus.OPEN
    
    def test_settings(self, temp_db):
        """Test settings storage."""
        temp_db.set_setting("theme", "dark")
        
        value = temp_db.get_setting("theme")
        assert value == "dark"
        
        default = temp_db.get_setting("nonexistent", "default")
        assert default == "default"


class TestPortfolio:
    """Tests for Portfolio management."""
    
    def test_portfolio_creation(self):
        """Test Portfolio creation."""
        portfolio = Portfolio()
        
        assert portfolio is not None


class TestRiskProfile:
    """Tests for Risk Profile calculations."""
    
    def test_risk_profile_creation(self):
        """Test PersonalRiskProfile creation."""
        profile = PersonalRiskProfile()
        
        assert profile is not None
    
    def test_tolerance_to_score(self):
        """Test risk tolerance calculation."""
        profile = PersonalRiskProfile()
        
        # Get risk tolerance (0-100)
        tolerance = profile.get_risk_tolerance()
        
        assert 0 <= tolerance <= 100
    
    def test_risk_level(self):
        """Test risk level retrieval."""
        profile = PersonalRiskProfile()
        
        level = profile.get_risk_level()
        
        assert level in [RiskLevel.CONSERVATIVE, RiskLevel.MODERATE, RiskLevel.AGGRESSIVE]


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
