"""Logging configuration for the application"""

import logging
import os
from datetime import datetime
from pathlib import Path


class Logger:
    """Centralized logging configuration"""
    
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance
    
    def __init__(self):
        if self._initialized:
            return
        
        self._initialized = True
        self._setup_logger()
    
    def _setup_logger(self):
        """Setup logging configuration"""
        # Create logs directory if it doesn't exist
        log_dir = Path(__file__).parent.parent.parent / 'logs'
        log_dir.mkdir(exist_ok=True)
        
        # Create log file with timestamp
        log_file = log_dir / f"scraper_{datetime.now().strftime('%Y%m%d')}.log"
        
        # Configure logging format
        log_format = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        date_format = '%Y-%m-%d %H:%M:%S'
        
        # Configure root logger
        logging.basicConfig(
            level=logging.INFO,
            format=log_format,
            datefmt=date_format,
            handlers=[
                logging.FileHandler(log_file),
                logging.StreamHandler()
            ]
        )
    
    @staticmethod
    def get_logger(name: str) -> logging.Logger:
        """Get a logger instance with the specified name"""
        return logging.getLogger(name)


# Initialize logger on import
Logger()


def get_logger(name: str) -> logging.Logger:
    """Convenience function to get a logger"""
    return Logger.get_logger(name)
