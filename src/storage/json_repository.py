"""JSON file storage repository"""

import json
from pathlib import Path
from typing import List, Dict, Any
from .base_repository import BaseRepository
from ..utils.logger import get_logger

logger = get_logger(__name__)


class JSONRepository(BaseRepository):
    """JSON file-based storage repository"""
    
    def __init__(self, file_path: Path):
        """
        Initialize JSON repository
        
        Args:
            file_path: Path to the JSON file
        """
        self.file_path = Path(file_path)
        self.file_path.parent.mkdir(parents=True, exist_ok=True)
    
    def save(self, data: List[Dict[str, Any]]) -> bool:
        """Save data to JSON file"""
        if not data:
            logger.warning("No data to save to JSON")
            return False
        
        try:
            # Remove MongoDB ObjectId if present
            clean_data = []
            for item in data:
                item_copy = item.copy()
                if '_id' in item_copy:
                    del item_copy['_id']
                clean_data.append(item_copy)
            
            with open(self.file_path, 'w', encoding='utf-8') as f:
                json.dump(clean_data, f, indent=2, ensure_ascii=False)
            
            logger.info(f"Saved {len(clean_data)} items to {self.file_path}")
            return True
        except Exception as e:
            logger.error(f"Error saving to JSON: {str(e)}")
            return False
    
    def get_all(self) -> List[Dict[str, Any]]:
        """Retrieve all data from JSON file"""
        try:
            if not self.file_path.exists():
                logger.warning(f"JSON file not found: {self.file_path}")
                return []
            
            with open(self.file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            logger.info(f"Loaded {len(data)} items from {self.file_path}")
            return data
        except Exception as e:
            logger.error(f"Error reading JSON: {str(e)}")
            return []
    
    def clear(self) -> bool:
        """Clear JSON file"""
        try:
            if self.file_path.exists():
                self.file_path.unlink()
                logger.info(f"Cleared JSON file: {self.file_path}")
            return True
        except Exception as e:
            logger.error(f"Error clearing JSON: {str(e)}")
            return False
    
    def exists(self) -> bool:
        """Check if JSON file exists and has data"""
        if not self.file_path.exists():
            return False
        
        try:
            with open(self.file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
                return len(data) > 0
        except:
            return False
