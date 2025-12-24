"""Configuration management for the application"""

import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Base directory
BASE_DIR = Path(__file__).parent.parent

# WithPoli Credentials
WITHPOLI_EMAIL = os.getenv('WITHPOLI_EMAIL', 'SHARMADEEP5212@GMAIL.COM')
WITHPOLI_PASSWORD = os.getenv('WITHPOLI_PASSWORD', 'Deepak@1234')

# MongoDB Configuration
MONGODB_HOST = os.getenv('MONGODB_HOST', 'localhost')
MONGODB_PORT = int(os.getenv('MONGODB_PORT', 27017))
MONGODB_DATABASE = os.getenv('MONGODB_DATABASE', 'flask_db')
MONGODB_COLLECTION = os.getenv('MONGODB_COLLECTION', 'withpoli_jobs')

# Flask Configuration
FLASK_HOST = os.getenv('FLASK_HOST', '0.0.0.0')
FLASK_PORT = int(os.getenv('FLASK_PORT', 5000))
FLASK_DEBUG = os.getenv('FLASK_DEBUG', 'False').lower() == 'true'

# Scraper Configuration
DEFAULT_MAX_JOBS = int(os.getenv('DEFAULT_MAX_JOBS', 20))
SCRAPER_HEADLESS = os.getenv('SCRAPER_HEADLESS', 'False').lower() == 'true'
SCRAPER_IMPLICIT_WAIT = int(os.getenv('SCRAPER_IMPLICIT_WAIT', 20))

# Data Storage Paths
DATA_DIR = BASE_DIR / 'data'
LOGS_DIR = BASE_DIR / 'logs'

# Ensure directories exist
DATA_DIR.mkdir(exist_ok=True)
LOGS_DIR.mkdir(exist_ok=True)

# Default file paths
DEFAULT_JSON_FILE = DATA_DIR / 'withpoli_jobs.json'
DEFAULT_CSV_FILE = DATA_DIR / 'withpoli_jobs.csv'

# URLs
WITHPOLI_LOGIN_URL = 'https://app.withpoli.com/sign-in'
WITHPOLI_JOBS_URL = 'https://app.withpoli.com/jobs'
