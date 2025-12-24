"""Test suite for the scraper"""

import unittest
from pathlib import Path
import sys

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.storage.json_repository import JSONRepository
from src.storage.csv_repository import CSVRepository


class TestJSONRepository(unittest.TestCase):
    """Test JSON repository"""
    
    def setUp(self):
        self.test_file = Path(__file__).parent / 'test_data.json'
        self.repo = JSONRepository(self.test_file)
        self.sample_data = [
            {'job_title': 'Test Job', 'company_name': 'Test Company'}
        ]
    
    def tearDown(self):
        if self.test_file.exists():
            self.test_file.unlink()
    
    def test_save_and_get(self):
        """Test saving and retrieving data"""
        # Save
        result = self.repo.save(self.sample_data)
        self.assertTrue(result)
        
        # Get
        data = self.repo.get_all()
        self.assertEqual(len(data), 1)
        self.assertEqual(data[0]['job_title'], 'Test Job')
    
    def test_exists(self):
        """Test exists check"""
        # Initially doesn't exist
        self.assertFalse(self.repo.exists())
        
        # After saving, exists
        self.repo.save(self.sample_data)
        self.assertTrue(self.repo.exists())


class TestCSVRepository(unittest.TestCase):
    """Test CSV repository"""
    
    def setUp(self):
        self.test_file = Path(__file__).parent / 'test_data.csv'
        self.repo = CSVRepository(self.test_file)
        self.sample_data = [
            {
                'job_title': 'Test Job',
                'company_name': 'Test Company',
                'location': 'Test Location'
            }
        ]
    
    def tearDown(self):
        if self.test_file.exists():
            self.test_file.unlink()
    
    def test_save_and_get(self):
        """Test saving and retrieving data"""
        # Save
        result = self.repo.save(self.sample_data)
        self.assertTrue(result)
        
        # Get
        data = self.repo.get_all()
        self.assertEqual(len(data), 1)
        self.assertEqual(data[0]['job_title'], 'Test Job')


if __name__ == '__main__':
    unittest.main()
