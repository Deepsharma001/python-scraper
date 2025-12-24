# WithPoli Job Scraper

A scalable, production-ready web scraping application for extracting job postings from WithPoli. Built with modern software architecture principles, featuring modular design, multiple storage options, and both CLI and REST API interfaces.

## 🏗️ Architecture

```
scrper/
├── src/                    # Source code
│   ├── api/               # Flask REST API
│   │   ├── app.py        # Application factory
│   │   ├── routes.py     # API endpoints
│   │   └── services.py   # Business logic layer
│   ├── scrapers/          # Scraper modules
│   │   ├── base_scraper.py
│   │   ├── withpoli_scraper.py
│   │   └── withpoli_parser.py
│   ├── storage/           # Data persistence layer
│   │   ├── base_repository.py
│   │   ├── json_repository.py
│   │   ├── csv_repository.py
│   │   └── mongodb_repository.py
│   └── utils/             # Utility modules
│       ├── logger.py      # Logging configuration
│       └── driver_manager.py
├── config/                # Configuration management
│   └── config.py
├── tests/                 # Test suite (future)
├── data/                  # Output data files
├── logs/                  # Application logs
├── app.py                 # Flask API entry point
├── run_scraper.py        # CLI entry point
├── requirements.txt       # Python dependencies
└── .env.example          # Environment variables template
```

## ✨ Features

### Core Features
- ✅ **Selenium-based web scraping** with automatic ChromeDriver management
- ✅ **Multiple storage options**: JSON, CSV, and MongoDB
- ✅ **Dual interface**: REST API and Command-line interface
- ✅ **Modular architecture** with clear separation of concerns
- ✅ **Comprehensive logging** with file and console output
- ✅ **Configuration management** via environment variables
- ✅ **Repository pattern** for data persistence
- ✅ **Error handling** and graceful degradation

### Scraped Data Fields
- Job title, company name, company logo
- Salary, location, job type, job level
- Posted date, job description
- Apply link, company website, company LinkedIn
- Visa sponsorship information
- Tags: new posting, graduate visa suitable, licensed sponsor

## 🚀 Quick Start

### Prerequisites

**Option 1: Docker (Recommended)**
- Docker & Docker Compose installed
- 4GB RAM minimum

**Option 2: Local Python**
- Python 3.8+
- Chrome browser
- MongoDB (optional, for MongoDB storage)

### Installation

#### 🐳 Option A: Docker (Easiest - Recommended)

```bash
# 1. Clone/navigate to project
cd /home/deepak/Desktop/scrper

# 2. Configure credentials
cp .env.example .env
nano .env  # Edit with your credentials

# 3. Build and run
docker-compose up -d

# API available at http://localhost:5000
```

**See [DOCKER_GUIDE.md](DOCKER_GUIDE.md) for complete Docker documentation.**

#### 💻 Option B: Local Python Installation

1. **Clone or navigate to the project directory**
```bash
cd /home/deepak/Desktop/scrper
```

2. **Create virtual environment**
```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

4. **Configure environment variables**
```bash
cp .env.example .env
# Edit .env with your credentials
nano .env  # or use any text editor
```

### Configuration

Edit `.env` file with your settings:

```env
# WithPoli Credentials
WITHPOLI_EMAIL=your_email@example.com
WITHPOLI_PASSWORD=your_password

# MongoDB Configuration (optional)
MONGODB_HOST=localhost
MONGODB_PORT=27017
MONGODB_DATABASE=flask_db
MONGODB_COLLECTION=withpoli_jobs

# Flask Configuration
FLASK_HOST=0.0.0.0
FLASK_PORT=5000
FLASK_DEBUG=False

# Scraper Configuration
DEFAULT_MAX_JOBS=20
SCRAPER_HEADLESS=False
SCRAPER_IMPLICIT_WAIT=20
```

## 📖 Usage

### Option 1: Command Line Interface (Recommended for Testing)

**Basic usage:**
```bash
python run_scraper.py
```

**With options:**
```bash
python run_scraper.py --max-jobs 50 --headless
```

**Available options:**
```bash
python run_scraper.py --help

Options:
  --max-jobs N      Maximum number of jobs to scrape (default: 20)
  --email EMAIL     Login email (optional, uses config default)
  --password PASS   Login password (optional, uses config default)
  --headless        Run browser in headless mode
  --no-json         Do not save to JSON file
  --no-csv          Do not save to CSV file
  --no-mongodb      Do not save to MongoDB
```

### Option 2: REST API (Recommended for Production)

**Start the API server:**
```bash
python app.py
```

The server will start on `http://localhost:5000`

**API Endpoints:**

#### 1. Get API Information
```bash
curl http://localhost:5000/
```

#### 2. Trigger Scraper (with default credentials)
```bash
curl -X POST http://localhost:5000/scrape-withpoli \
  -H "Content-Type: application/json" \
  -d '{"max_jobs": 20}'
```

#### 3. Trigger Scraper (with custom credentials)
```bash
curl -X POST http://localhost:5000/scrape-withpoli \
  -H "Content-Type: application/json" \
  -d '{
    "email": "your@email.com",
    "password": "your_password",
    "max_jobs": 50
  }'
```

#### 4. Get Scraped Jobs
```bash
# From JSON (default)
curl http://localhost:5000/jobs

# From CSV
curl http://localhost:5000/jobs?source=csv

# From MongoDB
curl http://localhost:5000/jobs?source=mongodb
```

#### 5. Download Files
```bash
# Download JSON
curl -O http://localhost:5000/download/json

# Download CSV
curl -O http://localhost:5000/download/csv
```

#### 6. Health Check
```bash
curl http://localhost:5000/health
```

## 📊 Data Storage

### Output Files
- **JSON**: `data/withpoli_jobs.json` - Full structured data
- **CSV**: `data/withpoli_jobs.csv` - Spreadsheet-compatible format
- **MongoDB**: `flask_db.withpoli_jobs` collection (if configured)

### Sample JSON Output
```json
[
  {
    "job_title": "Software Engineer",
    "company_name": "Tech Company",
    "company_logo": "https://...",
    "salary": "N/A",
    "posted_date": "2 days ago",
    "location": "London, UK",
    "job_type": "Full-time",
    "job_level": "Mid-level",
    "apply_link": "https://...",
    "job_description": "...",
    "visa_sponsorship_likely": true,
    "visa_sponsorship_mentioned": false,
    "new_posting": true,
    "graduate_visa_suitable": true,
    "licensed_sponsor": false,
    "other_tags": "Remote work available",
    "company_website": "https://...",
    "company_linkedin": "https://...",
    "data_source": "WP",
    "scraped_at": "2025-12-24T10:30:00"
  }
]
```

## 🧪 Testing

### Manual Testing
Run the CLI with a small number of jobs:
```bash
python run_scraper.py --max-jobs 5
```

### API Testing
Use the provided `api_examples.sh` or test manually:
```bash
# Test scraping
curl -X POST http://localhost:5000/scrape-withpoli \
  -H "Content-Type: application/json" \
  -d '{"max_jobs": 5}'

# Verify results
curl http://localhost:5000/jobs
```

## 🔧 Development

### Project Structure Explained

**`src/scrapers/`** - Scraping logic
- `base_scraper.py`: Abstract interface for all scrapers
- `withpoli_scraper.py`: Main scraper implementation
- `withpoli_parser.py`: HTML parsing and data extraction

**`src/storage/`** - Data persistence
- `base_repository.py`: Abstract repository interface
- Concrete implementations for JSON, CSV, MongoDB
- Easy to add new storage backends

**`src/api/`** - REST API
- `app.py`: Flask application factory
- `routes.py`: HTTP endpoints
- `services.py`: Business logic layer

**`src/utils/`** - Shared utilities
- `logger.py`: Centralized logging
- `driver_manager.py`: Selenium WebDriver management

**`config/`** - Configuration
- Environment-based configuration
- Centralized settings management

### Adding a New Scraper

1. Create new scraper class inheriting from `BaseScraper`
2. Implement required methods: `login()`, `scrape()`, `cleanup()`
3. Create parser class for data extraction
4. Add service methods in `src/api/services.py`
5. Add routes in `src/api/routes.py`

### Adding a New Storage Backend

1. Create new repository class inheriting from `BaseRepository`
2. Implement methods: `save()`, `get_all()`, `clear()`, `exists()`
3. Update `services.py` to use the new repository

## 📝 Logging

Logs are stored in the `logs/` directory with daily rotation:
- **Format**: `scraper_YYYYMMDD.log`
- **Levels**: INFO, WARNING, ERROR
- **Output**: Both file and console

View logs:
```bash
tail -f logs/scraper_$(date +%Y%m%d).log
```

## 🔒 Security Best Practices

1. **Never commit `.env` file** - Use `.env.example` as template
2. **Use environment variables** for sensitive data
3. **Rotate credentials regularly**
4. **Run in headless mode** in production (`SCRAPER_HEADLESS=True`)
5. **Restrict API access** using firewall or reverse proxy

## 🐛 Troubleshooting

### Common Issues

**ChromeDriver issues:**
```bash
# Manually install ChromeDriver
pip install --upgrade webdriver-manager
```

**MongoDB connection failed:**
- Ensure MongoDB is running: `sudo systemctl start mongod`
- Check connection settings in `.env`
- MongoDB is optional - JSON/CSV will still work

**Login failed:**
- Verify credentials in `.env`
- Check if WithPoli website structure changed
- Review logs in `logs/` directory

**Import errors:**
- Ensure you're in project root directory
- Activate virtual environment
- Reinstall dependencies: `pip install -r requirements.txt`

## 📈 Scalability Features

1. **Modular Architecture**: Easy to extend and maintain
2. **Repository Pattern**: Swap storage backends without code changes
3. **Service Layer**: Business logic separated from API
4. **Configuration Management**: Environment-based settings
5. **Logging**: Comprehensive monitoring and debugging
6. **Error Handling**: Graceful degradation and recovery

## 🎯 Future Enhancements

- [ ] Add unit and integration tests
- [ ] Implement rate limiting for API
- [ ] Add authentication/authorization
- [ ] Support for multiple job sites
- [ ] Scheduled scraping with cron/celery
- [ ] Data deduplication
- [ ] Email notifications
- [ ] Web UI dashboard
- [ ] Docker containerization
- [ ] CI/CD pipeline

## 📄 License

This project is for educational and personal use.

## 👤 Author

**Deepak Sharma**
- Email: SHARMADEEP5212@GMAIL.COM

## 🤝 Contributing

Contributions, issues, and feature requests are welcome!

## ⭐ Support

Give a ⭐️ if this project helped you!

---

**Note**: This scraper is designed for personal use. Please respect WithPoli's terms of service and implement appropriate rate limiting when scraping.
