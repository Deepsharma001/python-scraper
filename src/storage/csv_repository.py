"""CSV file storage repository"""

import csv
from pathlib import Path
from typing import List, Dict, Any
from .base_repository import BaseRepository
from ..utils.logger import get_logger

logger = get_logger(__name__)


class CSVRepository(BaseRepository):
    """CSV file-based storage repository"""
    
    # Define CSV columns in order
    FIELDNAMES = [
        'job_title', 'company_name', 'company_logo', 'salary',
        'posted_date', 'location', 'apply_link', 'data_source',
        'job_description', 'job_type', 'job_level',
        'visa_sponsorship_likely', 'visa_sponsorship_mentioned',
        'new_posting', 'graduate_visa_suitable', 'licensed_sponsor',
        'other_tags', 'company_website', 'company_linkedin',
        'company_description', 'qualifications', 'additional_information',
        'department', 'company_twitter', 'company_instagram', 'date_posted',
        'scraped_at'
    ]
    
    def __init__(self, file_path: Path):
        """
        Initialize CSV repository
        
        Args:
            file_path: Path to the CSV file
        """
        self.file_path = Path(file_path)
        self.file_path.parent.mkdir(parents=True, exist_ok=True)
    
    def save(self, data: List[Dict[str, Any]]) -> bool:
        """Save data to CSV file"""
        if not data:
            logger.warning("No data to save to CSV")
            return False
        
        try:
            with open(self.file_path, 'w', newline='', encoding='utf-8') as f:
                writer = csv.DictWriter(f, fieldnames=self.FIELDNAMES, extrasaction='ignore')
                writer.writeheader()
                writer.writerows(data)
            
            logger.info(f"Saved {len(data)} items to {self.file_path}")
            return True
        except Exception as e:
            logger.error(f"Error saving to CSV: {str(e)}")
            return False
    
    def get_all(self) -> List[Dict[str, Any]]:
        """Retrieve all data from CSV file"""
        try:
            if not self.file_path.exists():
                logger.warning(f"CSV file not found: {self.file_path}")
                return []
            
            with open(self.file_path, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                data = list(reader)
            
            logger.info(f"Loaded {len(data)} items from {self.file_path}")
            return data
        except Exception as e:
            logger.error(f"Error reading CSV: {str(e)}")
            return []
    
    def clear(self) -> bool:
        """Clear CSV file"""
        try:
            if self.file_path.exists():
                self.file_path.unlink()
                logger.info(f"Cleared CSV file: {self.file_path}")
            return True
        except Exception as e:
            logger.error(f"Error clearing CSV: {str(e)}")
            return False
    
    def exists(self) -> bool:
        """Check if CSV file exists and has data"""
        if not self.file_path.exists():
            return False
        
        try:
            with open(self.file_path, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                # Try to read first row
                next(reader, None)
                return True
        except:
            return False
