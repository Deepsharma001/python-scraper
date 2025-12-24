# 📦 Migration Guide

## Moving from Old to New Architecture

This guide helps you migrate from the old flat structure to the new modular architecture.

### What Changed

#### Old Structure
```
scrper/
├── main.py
├── withpoli_scraper.py
├── test_withpoli.py
└── withpoli_jobs.json
```

#### New Structure
```
scrper/
├── src/
│   ├── api/          # Flask API (replaces main.py)
│   ├── scrapers/     # Scraper modules (refactored withpoli_scraper.py)
│   ├── storage/      # Data persistence layer (NEW)
│   └── utils/        # Utilities (NEW)
├── config/           # Configuration (NEW)
├── tests/            # Test suite (replaces test_withpoli.py)
├── data/             # Output files (replaces root-level JSON)
├── app.py            # API entry point (replaces main.py)
└── run_scraper.py    # CLI entry point (replaces test_withpoli.py)
```

### Migration Steps

#### 1. Backup Your Data
```bash
# Backup existing data files
mkdir -p backup
cp withpoli_jobs.json backup/ 2>/dev/null || true
cp withpoli_jobs.csv backup/ 2>/dev/null || true
```

#### 2. Install New Dependencies
```bash
# Activate your virtual environment
source venv/bin/activate

# Install/update dependencies
pip install -r requirements.txt
```

#### 3. Configure Environment
```bash
# Copy environment template
cp .env.example .env

# Edit with your credentials
nano .env  # or your preferred editor
```

**Important**: Your old credentials from `withpoli_scraper.py` should be moved to `.env`:
```env
WITHPOLI_EMAIL=SHARMADEEP5212@GMAIL.COM
WITHPOLI_PASSWORD=Deepak@1234
```

#### 4. Update Your Workflow

**Old Way (main.py):**
```bash
python main.py
```

**New Way (API):**
```bash
python app.py
```

**Old Way (test_withpoli.py):**
```bash
python test_withpoli.py
```

**New Way (CLI):**
```bash
python run_scraper.py
```

#### 5. Update Your Scripts

If you have scripts calling the old API:

**Old:**
```bash
curl -X POST http://localhost:5000/scrape-withpoli
```

**New:**
```bash
curl -X POST http://localhost:5000/scrape-withpoli \
  -H "Content-Type: application/json" \
  -d '{"max_jobs": 20}'
```

#### 6. Data File Locations

**Old:**
- `withpoli_jobs.json` (root directory)
- `withpoli_jobs.csv` (root directory)

**New:**
- `data/withpoli_jobs.json`
- `data/withpoli_jobs.csv`

**To access old data:**
```bash
# Move old files to new location
mv withpoli_jobs.json data/ 2>/dev/null || true
mv withpoli_jobs.csv data/ 2>/dev/null || true
```

### API Changes

#### Endpoint Updates

| Old Endpoint | New Endpoint | Notes |
|-------------|--------------|-------|
| `/scrape-withpoli` | `/scrape-withpoli` | ✅ Same |
| `/withpoli-jobs` | `/jobs` | ⚠️ Changed |
| `/download-withpoli-json` | `/download/json` | ⚠️ Changed |
| `/download-withpoli-csv` | `/download/csv` | ⚠️ Changed |
| N/A | `/health` | ✨ New |

#### Response Format

Responses are more consistent now:

```json
{
  "status": "success",
  "message": "...",
  "jobs_count": 20,
  "jobs": [...]
}
```

### Code Migration

If you were importing from the old code:

**Old:**
```python
from withpoli_scraper import WithPoliScraper

scraper = WithPoliScraper(email, password)
jobs = scraper.scrape_all_jobs(max_jobs=20)
scraper.save_to_json()
```

**New:**
```python
from src.scrapers.withpoli_scraper import WithPoliScraper
from src.storage.json_repository import JSONRepository
import config

scraper = WithPoliScraper(email, password)
jobs = scraper.scrape(max_items=20)
scraper.cleanup()

# Save using repository
json_repo = JSONRepository(config.DEFAULT_JSON_FILE)
json_repo.save(jobs)
```

### Benefits of New Architecture

1. **Separation of Concerns**: Scraper, storage, and API are independent
2. **Testability**: Each component can be tested in isolation
3. **Maintainability**: Changes in one area don't affect others
4. **Scalability**: Easy to add new scrapers or storage backends
5. **Configuration**: Centralized, environment-based configuration
6. **Logging**: Comprehensive logging for debugging
7. **Error Handling**: Better error management and recovery

### Troubleshooting

**Issue: Import errors**
```bash
# Solution: Ensure you're in the project root
cd /home/deepak/Desktop/scrper
python app.py
```

**Issue: Can't find config module**
```bash
# Solution: Make sure config directory is in Python path
export PYTHONPATH="${PYTHONPATH}:$(pwd)"
python app.py
```

**Issue: Data files not found**
```bash
# Solution: Check data directory exists
ls -la data/
# If not, it will be created automatically on first run
```

### Rollback Plan

If you need to rollback to the old version:

```bash
# Your old files are preserved:
# - main_old.py
# - main.py (old version, if needed)
# - withpoli_scraper.py (old version)

# To use old version:
git checkout <old-commit>  # if using git
# or manually restore backup files
```

### Need Help?

- Check logs in `logs/` directory
- Review README.md for detailed documentation
- Run tests: `python -m pytest tests/`

### Cleanup (Optional)

After confirming the new architecture works:

```bash
# Remove old files (backup first!)
rm main_old.py
rm test_withpoli.py  # if not needed
rm api_examples.sh  # if not needed
```

---

**Note**: Keep `main_old.py` and other backup files until you're confident the new system works for your use case!
