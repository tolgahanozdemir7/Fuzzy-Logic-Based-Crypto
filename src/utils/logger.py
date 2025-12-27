"""
Centralized Logging Configuration

This module provides production-ready logging for the fuzzy trading system.

Usage:
    from src.utils.logger import get_logger
    
    logger = get_logger(__name__)
    logger.info("Processing started")
    logger.error("Error occurred", exc_info=True)
"""

import logging
import logging.handlers
import os
import sys
from datetime import datetime
from typing import Optional


class FuzzyTradingLogger:
    """
    Centralized logging configuration for the fuzzy trading system.
    
    Features:
        - Console and file logging
        - Log rotation (10MB max, 5 backups)
        - Colored console output
        - Configurable log levels
    """
    
    _instance = None
    _initialized = False
    
    # Log format
    CONSOLE_FORMAT = "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s"
    FILE_FORMAT = "%(asctime)s | %(levelname)-8s | %(name)s | %(filename)s:%(lineno)d | %(message)s"
    DATE_FORMAT = "%Y-%m-%d %H:%M:%S"
    
    # Colors for console (ANSI codes)
    COLORS = {
        'DEBUG': '\033[36m',     # Cyan
        'INFO': '\033[32m',      # Green
        'WARNING': '\033[33m',   # Yellow
        'ERROR': '\033[31m',     # Red
        'CRITICAL': '\033[35m',  # Magenta
        'RESET': '\033[0m'       # Reset
    }
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self):
        if FuzzyTradingLogger._initialized:
            return
        
        self.log_level = os.environ.get('LOG_LEVEL', 'INFO').upper()
        self.log_dir = os.environ.get('LOG_DIR', 'logs')
        self.enable_colors = os.environ.get('LOG_COLORS', 'true').lower() == 'true'
        
        # Create log directory
        if not os.path.exists(self.log_dir):
            os.makedirs(self.log_dir, exist_ok=True)
        
        FuzzyTradingLogger._initialized = True
    
    def get_logger(self, name: str) -> logging.Logger:
        """
        Get a configured logger for the given module name.
        
        Args:
            name: Module name (usually __name__)
        
        Returns:
            logging.Logger: Configured logger instance
        """
        logger = logging.getLogger(name)
        
        # Only configure if not already configured
        if not logger.handlers:
            logger.setLevel(getattr(logging, self.log_level))
            
            # Console handler with colors
            console_handler = logging.StreamHandler(sys.stdout)
            console_handler.setLevel(logging.DEBUG)
            
            if self.enable_colors:
                console_handler.setFormatter(ColoredFormatter(
                    self.CONSOLE_FORMAT, 
                    self.DATE_FORMAT,
                    self.COLORS
                ))
            else:
                console_handler.setFormatter(logging.Formatter(
                    self.CONSOLE_FORMAT,
                    self.DATE_FORMAT
                ))
            
            logger.addHandler(console_handler)
            
            # File handler with rotation
            log_file = os.path.join(self.log_dir, 'fuzzy_trading.log')
            file_handler = logging.handlers.RotatingFileHandler(
                log_file,
                maxBytes=10 * 1024 * 1024,  # 10 MB
                backupCount=5,
                encoding='utf-8'
            )
            file_handler.setLevel(logging.DEBUG)
            file_handler.setFormatter(logging.Formatter(
                self.FILE_FORMAT,
                self.DATE_FORMAT
            ))
            
            logger.addHandler(file_handler)
            
            # Prevent propagation to root logger
            logger.propagate = False
        
        return logger


class ColoredFormatter(logging.Formatter):
    """Custom formatter that adds colors to log levels."""
    
    def __init__(self, fmt: str, datefmt: str, colors: dict):
        super().__init__(fmt, datefmt)
        self.colors = colors
    
    def format(self, record: logging.LogRecord) -> str:
        # Add color to level name
        levelname = record.levelname
        if levelname in self.colors:
            record.levelname = f"{self.colors[levelname]}{levelname}{self.colors['RESET']}"
        
        return super().format(record)


# Singleton instance
_logger_factory = FuzzyTradingLogger()


def get_logger(name: str) -> logging.Logger:
    """
    Get a configured logger for the given module.
    
    Args:
        name: Module name (usually __name__)
    
    Returns:
        logging.Logger: Configured logger
    
    Example:
        from src.utils.logger import get_logger
        
        logger = get_logger(__name__)
        logger.info("Analysis started")
        logger.warning("High volatility detected")
        logger.error("API error", exc_info=True)
    """
    return _logger_factory.get_logger(name)


def set_log_level(level: str) -> None:
    """
    Set the global log level.
    
    Args:
        level: Log level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
    """
    os.environ['LOG_LEVEL'] = level.upper()


if __name__ == "__main__":
    # Test logging
    logger = get_logger("test")
    
    logger.debug("This is a debug message")
    logger.info("This is an info message")
    logger.warning("This is a warning message")
    logger.error("This is an error message")
    logger.critical("This is a critical message")
    
    try:
        raise ValueError("Test exception")
    except Exception:
        logger.exception("Exception occurred")
