# 📌 Quick Reference Card

## WithPoli Job Scraper v2.0

### 🚀 Quick Start

```bash
# Setup (first time only)
./setup.sh

# Configure credentials
nano .env

# Run scraper (CLI)
python run_scraper.py --max-jobs 10

# Or start API server
python app.py
```

---

## 📂 Project Structure

```
scrper/
├── app.py              # Start API server
├── run_scraper.py      # Run scraper CLI
├── src/                # Source code
├── config/             # Configuration
├── data/               # Output files
├── logs/               # Log files
└── tests/              # Tests
```

---

## 🔧 Common Commands

### CLI Commands
```bash
# Basic scrape
python run_scraper.py

# Scrape N jobs
python run_scraper.py --max-jobs 50

# Headless mode
python run_scraper.py --headless

# Help
python run_scraper.py --help
```

### API Commands
```bash
# Start server
python app.py

# Health check
curl http://localhost:5000/health

# Trigger scraping
curl -X POST http://localhost:5000/scrape-withpoli \
  -H "Content-Type: application/json" \
  -d '{"max_jobs": 20}'

# Get jobs
curl http://localhost:5000/jobs

# Download JSON
curl -O http://localhost:5000/download/json

# Download CSV
curl -O http://localhost:5000/download/csv
```

---

## 📍 API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/` | API documentation |
| GET | `/health` | Health check |
| POST | `/scrape-withpoli` | Start scraping |
| GET | `/scrape-withpoli` | Get scraper info |
| GET | `/jobs` | Get scraped jobs |
| GET | `/download/json` | Download JSON file |
| GET | `/download/csv` | Download CSV file |

---

## 🔑 Environment Variables

```env
# Required
WITHPOLI_EMAIL=your_email@example.com
WITHPOLI_PASSWORD=your_password

# Optional (with defaults)
DEFAULT_MAX_JOBS=20
SCRAPER_HEADLESS=False
FLASK_PORT=5000
MONGODB_HOST=localhost
```

---

## 📁 File Locations

| Type | Location |
|------|----------|
| JSON output | `data/withpoli_jobs.json` |
| CSV output | `data/withpoli_jobs.csv` |
| Logs | `logs/scraper_YYYYMMDD.log` |
| Config | `.env` |

---

## 🐛 Troubleshooting

### Can't import config
```bash
export PYTHONPATH="${PYTHONPATH}:$(pwd)"
```

### ChromeDriver issues
```bash
pip install --upgrade webdriver-manager
```

### MongoDB connection failed
MongoDB is optional - JSON/CSV will still work

### Check logs
```bash
tail -f logs/scraper_$(date +%Y%m%d).log
```

---

## 📦 Dependencies

```bash
# Install
pip install -r requirements.txt

# Main dependencies
- selenium
- webdriver-manager
- flask
- pymongo
- python-dotenv
```

---

## 🔄 Common Tasks

### Update credentials
```bash
nano .env
# Edit WITHPOLI_EMAIL and WITHPOLI_PASSWORD
```

### View scraped data
```bash
# JSON
cat data/withpoli_jobs.json | python3 -m json.tool | less

# CSV
column -s, -t < data/withpoli_jobs.csv | less
```

### Clear data
```bash
rm data/*.json data/*.csv
```

### View logs
```bash
# Today's log
tail -f logs/scraper_$(date +%Y%m%d).log

# All logs
ls -lh logs/

# Search logs
grep ERROR logs/*.log
```

---

## 🧪 Testing

### Test with 5 jobs
```bash
python run_scraper.py --max-jobs 5
```

### Run unit tests
```bash
python -m pytest tests/
```

### Test API
```bash
# Terminal 1: Start server
python app.py

# Terminal 2: Run tests
./examples.sh
```

---

## 📚 Documentation

| File | Description |
|------|-------------|
| `README.md` | Complete user guide |
| `ARCHITECTURE.md` | Technical architecture |
| `MIGRATION_GUIDE.md` | Migration from v1 |
| `PROJECT_SUMMARY.md` | Project overview |
| `QUICK_REFERENCE.md` | This file |

---

## 🆘 Getting Help

1. Check logs: `logs/scraper_*.log`
2. Read README.md
3. Review ARCHITECTURE.md
4. Check MIGRATION_GUIDE.md

---

## ⚡ Pro Tips

1. **Use headless mode in production**
   ```bash
   python run_scraper.py --headless
   ```

2. **Start with small batches**
   ```bash
   python run_scraper.py --max-jobs 5
   ```

3. **Monitor logs in real-time**
   ```bash
   tail -f logs/scraper_$(date +%Y%m%d).log
   ```

4. **Use environment variables**
   Never hardcode credentials!

5. **Backup data regularly**
   ```bash
   cp data/withpoli_jobs.json backup/
   ```

---

## 🎯 Common Workflows

### Daily Scraping
```bash
# Activate venv
source venv/bin/activate

# Run scraper
python run_scraper.py --max-jobs 50

# Check results
wc -l data/withpoli_jobs.csv
```

### Production API
```bash
# Start server
gunicorn -w 4 -b 0.0.0.0:5000 app:app

# Test
curl http://localhost:5000/health
```

### Development
```bash
# Edit code
nano src/scrapers/withpoli_scraper.py

# Test
python run_scraper.py --max-jobs 5

# Check logs
tail logs/scraper_*.log
```

---

## 📊 Status Codes

| Code | Meaning |
|------|---------|
| 200 | Success |
| 400 | Bad request |
| 404 | Not found |
| 500 | Server error |

---

**Version**: 2.0.0  
**Last Updated**: December 24, 2025

For detailed information, see **README.md**
