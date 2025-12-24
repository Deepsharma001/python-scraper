"""Base scraper interface"""

from abc import ABC, abstractmethod
from typing import List, Dict, Any


class BaseScraper(ABC):
    """Abstract base class for web scrapers"""
    
    @abstractmethod
    def login(self) -> bool:
        """
        Login to the target website
        
        Returns:
            True if login successful, False otherwise
        """
        pass
    
    @abstractmethod
    def scrape(self, max_items: int = 20) -> List[Dict[str, Any]]:
        """
        Scrape data from the website
        
        Args:
            max_items: Maximum number of items to scrape
            
        Returns:
            List of scraped data dictionaries
        """
        pass
    
    @abstractmethod
    def cleanup(self):
        """Cleanup resources after scraping"""
        pass
