"""Base repository interface for data storage"""

from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional


class BaseRepository(ABC):
    """Abstract base class for data repositories"""
    
    @abstractmethod
    def save(self, data: List[Dict[str, Any]]) -> bool:
        """
        Save data to storage
        
        Args:
            data: List of job dictionaries to save
            
        Returns:
            True if successful, False otherwise
        """
        pass
    
    @abstractmethod
    def get_all(self) -> List[Dict[str, Any]]:
        """
        Retrieve all data from storage
        
        Returns:
            List of job dictionaries
        """
        pass
    
    @abstractmethod
    def clear(self) -> bool:
        """
        Clear all data from storage
        
        Returns:
            True if successful, False otherwise
        """
        pass
    
    @abstractmethod
    def exists(self) -> bool:
        """
        Check if storage exists and has data
        
        Returns:
            True if storage exists and has data, False otherwise
        """
        pass
