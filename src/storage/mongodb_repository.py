"""MongoDB storage repository"""

from typing import List, Dict, Any
from pymongo import MongoClient
from pymongo.errors import ConnectionFailure, PyMongoError
from .base_repository import BaseRepository
from ..utils.logger import get_logger
import config

logger = get_logger(__name__)


class MongoDBRepository(BaseRepository):
    """MongoDB-based storage repository"""
    
    def __init__(self, host: str = None, port: int = None, 
                 database: str = None, collection: str = None):
        """
        Initialize MongoDB repository
        
        Args:
            host: MongoDB host
            port: MongoDB port
            database: Database name
            collection: Collection name
        """
        self.host = host or config.MONGODB_HOST
        self.port = port or config.MONGODB_PORT
        self.database_name = database or config.MONGODB_DATABASE
        self.collection_name = collection or config.MONGODB_COLLECTION
        
        self.client = None
        self.db = None
        self.collection = None
        self._connect()
    
    def _connect(self):
        """Establish connection to MongoDB"""
        try:
            self.client = MongoClient(self.host, self.port, serverSelectionTimeoutMS=5000)
            # Test connection
            self.client.server_info()
            self.db = self.client[self.database_name]
            self.collection = self.db[self.collection_name]
            logger.info(f"Connected to MongoDB: {self.host}:{self.port}/{self.database_name}")
        except ConnectionFailure as e:
            logger.error(f"Failed to connect to MongoDB: {str(e)}")
            self.client = None
        except Exception as e:
            logger.error(f"MongoDB connection error: {str(e)}")
            self.client = None
    
    def save(self, data: List[Dict[str, Any]]) -> bool:
        """Save data to MongoDB"""
        if not data:
            logger.warning("No data to save to MongoDB")
            return False
        
        if self.client is None:
            logger.error("MongoDB not connected")
            return False
        
        try:
            # Clear existing data (optional - can be configured)
            # self.collection.delete_many({})
            
            result = self.collection.insert_many(data)
            logger.info(f"Saved {len(result.inserted_ids)} items to MongoDB")
            return True
        except PyMongoError as e:
            logger.error(f"Error saving to MongoDB: {str(e)}")
            return False
    
    def get_all(self) -> List[Dict[str, Any]]:
        """Retrieve all data from MongoDB"""
        if self.client is None:
            logger.error("MongoDB not connected")
            return []
        
        try:
            data = list(self.collection.find({}))
            # Convert ObjectId to string
            for item in data:
                if '_id' in item:
                    item['_id'] = str(item['_id'])
            
            logger.info(f"Retrieved {len(data)} items from MongoDB")
            return data
        except PyMongoError as e:
            logger.error(f"Error reading from MongoDB: {str(e)}")
            return []
    
    def clear(self) -> bool:
        """Clear all data from MongoDB collection"""
        if self.client is None:
            logger.error("MongoDB not connected")
            return False
        
        try:
            result = self.collection.delete_many({})
            logger.info(f"Cleared {result.deleted_count} items from MongoDB")
            return True
        except PyMongoError as e:
            logger.error(f"Error clearing MongoDB: {str(e)}")
            return False
    
    def exists(self) -> bool:
        """Check if MongoDB collection exists and has data"""
        if self.client is None:
            return False
        
        try:
            count = self.collection.count_documents({})
            return count > 0
        except:
            return False
    
    def close(self):
        """Close MongoDB connection"""
        if self.client:
            self.client.close()
            logger.info("MongoDB connection closed")
