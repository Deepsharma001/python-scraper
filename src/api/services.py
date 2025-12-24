"""Service layer for scraper operations"""

from typing import Dict, Any, List
from pathlib import Path

from ..scrapers.withpoli_scraper import WithPoliScraper
from ..storage.json_repository import JSONRepository
from ..storage.csv_repository import CSVRepository
from ..storage.mongodb_repository import MongoDBRepository
from ..utils.logger import get_logger
import config

logger = get_logger(__name__)


class ScraperService:
    """Service layer for managing scraper operations"""
    
    def __init__(self):
        """Initialize scraper service"""
        self.json_repo = JSONRepository(config.DEFAULT_JSON_FILE)
        self.csv_repo = CSVRepository(config.DEFAULT_CSV_FILE)
        self.mongodb_repo = MongoDBRepository()
    
    def scrape_withpoli(self, email: str = None, password: str = None, 
                       max_jobs: int = None) -> Dict[str, Any]:
        """
        Scrape jobs from WithPoli
        
        Args:
            email: Login email (optional, uses config default)
            password: Login password (optional, uses config default)
            max_jobs: Maximum number of jobs to scrape
            
        Returns:
            Dictionary with status and results
        """
        max_jobs = max_jobs or config.DEFAULT_MAX_JOBS
        
        try:
            logger.info(f"Starting WithPoli scrape for {max_jobs} jobs")
            
            # Create scraper
            scraper = WithPoliScraper(email=email, password=password)
            
            # Scrape jobs
            jobs = scraper.scrape(max_items=max_jobs)
            
            # Cleanup
            scraper.cleanup()
            
            if not jobs:
                return {
                    'status': 'error',
                    'message': 'No jobs scraped',
                    'jobs_count': 0
                }
            
            # Save to storage
            self.json_repo.save(jobs)
            self.csv_repo.save(jobs)
            
            # Try MongoDB (optional)
            try:
                self.mongodb_repo.save(jobs)
            except Exception as e:
                logger.warning(f"MongoDB save failed: {str(e)}")
            
            logger.info(f"Successfully scraped {len(jobs)} jobs")
            
            return {
                'status': 'success',
                'message': f'Successfully scraped {len(jobs)} jobs',
                'jobs_count': len(jobs),
                'json_file': str(config.DEFAULT_JSON_FILE),
                'csv_file': str(config.DEFAULT_CSV_FILE),
                'jobs': jobs
            }
            
        except Exception as e:
            logger.error(f"Scraper service error: {str(e)}")
            return {
                'status': 'error',
                'message': str(e),
                'jobs_count': 0
            }
    
    def get_jobs(self, source: str = 'json') -> Dict[str, Any]:
        """
        Get scraped jobs from storage
        
        Args:
            source: Storage source ('json', 'csv', or 'mongodb')
            
        Returns:
            Dictionary with status and jobs
        """
        try:
            if source == 'json':
                jobs = self.json_repo.get_all()
            elif source == 'csv':
                jobs = self.csv_repo.get_all()
            elif source == 'mongodb':
                jobs = self.mongodb_repo.get_all()
            else:
                return {
                    'status': 'error',
                    'message': f'Invalid source: {source}'
                }
            
            if not jobs:
                return {
                    'status': 'error',
                    'message': 'No jobs found. Please run the scraper first.',
                    'count': 0
                }
            
            return {
                'status': 'success',
                'count': len(jobs),
                'jobs': jobs
            }
            
        except Exception as e:
            logger.error(f"Error getting jobs: {str(e)}")
            return {
                'status': 'error',
                'message': str(e)
            }
    
    def get_file_path(self, file_type: str) -> Path:
        """
        Get the path to a data file
        
        Args:
            file_type: Type of file ('json' or 'csv')
            
        Returns:
            Path object
        """
        if file_type == 'json':
            return config.DEFAULT_JSON_FILE
        elif file_type == 'csv':
            return config.DEFAULT_CSV_FILE
        else:
            raise ValueError(f"Invalid file type: {file_type}")
