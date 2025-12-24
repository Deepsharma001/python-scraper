# 🏗️ Architecture Overview

## System Architecture

```
┌─────────────────────────────────────────────────────────┐
│                    Client Layer                          │
├─────────────────────────────────────────────────────────┤
│  CLI Interface          │         REST API               │
│  (run_scraper.py)      │         (Flask)                │
└─────────────┬───────────┴──────────┬────────────────────┘
              │                      │
              └──────────┬───────────┘
                         │
            ┌────────────▼────────────┐
            │    Service Layer        │
            │  (Business Logic)       │
            │  - ScraperService       │
            └────────────┬────────────┘
                         │
        ┌────────────────┼────────────────┐
        │                │                │
  ┌─────▼──────┐  ┌─────▼──────┐  ┌────▼─────┐
  │  Scraper   │  │  Storage   │  │  Utils   │
  │   Layer    │  │   Layer    │  │  Layer   │
  └────────────┘  └────────────┘  └──────────┘
        │                │                │
  ┌─────▼──────┐  ┌─────▼──────┐  ┌────▼─────┐
  │ WithPoli   │  │ JSON       │  │ Logger   │
  │ Scraper    │  │ CSV        │  │ Driver   │
  │ Parser     │  │ MongoDB    │  │ Manager  │
  └────────────┘  └────────────┘  └──────────┘
        │
  ┌─────▼──────┐
  │  Selenium  │
  │  WebDriver │
  └────────────┘
```

## Component Responsibilities

### 1. Client Layer
**Purpose**: User interfaces

**Components**:
- **CLI (`run_scraper.py`)**: Command-line interface for direct scraping
- **REST API (`app.py`)**: HTTP interface for remote access

**Responsibilities**:
- Accept user input
- Format and validate requests
- Display results

### 2. Service Layer
**Purpose**: Business logic and orchestration

**Components**:
- **ScraperService**: Coordinates scraping operations

**Responsibilities**:
- Orchestrate scraper and storage operations
- Handle business logic
- Manage transactions
- Error handling and recovery

### 3. Scraper Layer
**Purpose**: Web scraping logic

**Components**:
- **BaseScraper**: Abstract interface
- **WithPoliScraper**: Main scraper implementation
- **WithPoliParser**: HTML parsing and data extraction

**Responsibilities**:
- Navigate websites
- Extract data from web pages
- Handle dynamic content
- Manage browser sessions

### 4. Storage Layer
**Purpose**: Data persistence

**Components**:
- **BaseRepository**: Abstract interface
- **JSONRepository**: JSON file storage
- **CSVRepository**: CSV file storage
- **MongoDBRepository**: MongoDB storage

**Responsibilities**:
- Save scraped data
- Retrieve stored data
- Manage data formats
- Handle storage errors

### 5. Utils Layer
**Purpose**: Cross-cutting concerns

**Components**:
- **Logger**: Logging configuration
- **DriverManager**: Selenium WebDriver management

**Responsibilities**:
- Centralized logging
- WebDriver lifecycle management
- Shared utilities

### 6. Config Layer
**Purpose**: Configuration management

**Components**:
- **config.py**: Centralized configuration
- **.env**: Environment variables

**Responsibilities**:
- Environment-based configuration
- Credential management
- Application settings

## Design Patterns Used

### 1. Repository Pattern
**Location**: `src/storage/`

**Purpose**: Abstract data access logic

**Benefits**:
- Swap storage backends without code changes
- Easy to test with mock repositories
- Clear separation of data access

```python
# Abstract interface
class BaseRepository(ABC):
    def save(self, data): pass
    def get_all(self): pass

# Concrete implementations
class JSONRepository(BaseRepository): ...
class CSVRepository(BaseRepository): ...
class MongoDBRepository(BaseRepository): ...
```

### 2. Factory Pattern
**Location**: `src/api/app.py`

**Purpose**: Create Flask application

**Benefits**:
- Flexible application configuration
- Easy testing with different configs
- Clean initialization

```python
def create_app():
    app = Flask(__name__)
    app.register_blueprint(api_bp)
    return app
```

### 3. Strategy Pattern
**Location**: `src/scrapers/`

**Purpose**: Different scraping strategies

**Benefits**:
- Easy to add new scrapers
- Consistent interface
- Polymorphic behavior

```python
class BaseScraper(ABC):
    def login(self): pass
    def scrape(self): pass
    def cleanup(self): pass
```

### 4. Singleton Pattern
**Location**: `src/utils/logger.py`

**Purpose**: Single logger instance

**Benefits**:
- Consistent logging configuration
- Single point of configuration
- Resource efficiency

```python
class Logger:
    _instance = None
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
```

## Data Flow

### Scraping Flow
```
User Request
    │
    ▼
Service Layer
    │
    ├──▶ Create Scraper
    │       │
    │       ├──▶ Setup Driver
    │       ├──▶ Login
    │       ├──▶ Navigate
    │       └──▶ Extract Data
    │           (Parser)
    │
    ▼
Storage Layer
    │
    ├──▶ JSON Repository
    ├──▶ CSV Repository
    └──▶ MongoDB Repository
    │
    ▼
Response to User
```

### API Request Flow
```
HTTP Request
    │
    ▼
Flask Route (routes.py)
    │
    ▼
Service Layer (services.py)
    │
    ├──▶ Scraper Layer
    └──▶ Storage Layer
    │
    ▼
HTTP Response (JSON)
```

## Scalability Considerations

### Horizontal Scaling
- **Stateless API**: Can run multiple instances behind load balancer
- **Separate scraping from API**: Deploy scraping as background jobs
- **Message Queue**: Add Celery for async scraping

### Vertical Scaling
- **Concurrent scraping**: Add asyncio or threading
- **Batch processing**: Scrape multiple pages in parallel
- **Connection pooling**: MongoDB connection pooling

### Storage Scaling
- **Sharding**: MongoDB sharding for large datasets
- **Partitioning**: Partition files by date/category
- **Caching**: Add Redis for frequently accessed data

## Security Architecture

### Authentication & Authorization
```
Client Request
    │
    ▼
API Gateway (Future)
    │
    ├──▶ JWT Validation
    ├──▶ Rate Limiting
    └──▶ Permission Check
    │
    ▼
Application Layer
```

### Data Protection
- Credentials in environment variables
- No hardcoded secrets
- Encrypted storage (future)
- HTTPS in production (future)

## Monitoring & Observability

### Logging Layers
1. **Application Logs**: Business logic events
2. **Error Logs**: Exceptions and failures
3. **Access Logs**: API requests (future)
4. **Audit Logs**: Data changes (future)

### Metrics (Future)
- Request rate
- Success/failure rate
- Response time
- Data volume

## Extension Points

### Adding New Scraper
1. Inherit from `BaseScraper`
2. Implement required methods
3. Create parser class
4. Add to service layer

### Adding New Storage
1. Inherit from `BaseRepository`
2. Implement required methods
3. Add to service layer
4. Update configuration

### Adding New API Endpoint
1. Add route to `routes.py`
2. Add service method to `services.py`
3. Update documentation

## Testing Strategy

### Unit Tests
- Test individual components in isolation
- Mock dependencies
- Fast execution

### Integration Tests
- Test component interactions
- Use test database
- Real browser (optional)

### End-to-End Tests
- Test full user workflows
- Production-like environment
- Automated CI/CD

## Deployment Options

### 1. Local Development
```bash
python app.py
```

### 2. Production Server
```bash
gunicorn -w 4 -b 0.0.0.0:5000 app:app
```

### 3. Docker (Future)
```dockerfile
FROM python:3.11-slim
COPY . /app
RUN pip install -r requirements.txt
CMD ["gunicorn", "app:app"]
```

### 4. Cloud Deployment (Future)
- AWS Lambda + API Gateway
- Google Cloud Run
- Heroku
- Digital Ocean

## Performance Optimization

### Current
- Efficient WebDriver management
- Minimal page waits
- Batch data operations

### Future
- Caching frequently accessed data
- Async scraping
- Database indexing
- CDN for static content

## Maintenance & Operations

### Health Checks
- `/health` endpoint
- Database connectivity
- Scraper availability

### Backup Strategy
- Daily JSON/CSV exports
- MongoDB backups
- Configuration backups

### Update Strategy
1. Test in development
2. Run test suite
3. Deploy to staging
4. Deploy to production
5. Monitor logs

---

**Note**: This architecture is designed to be modular, maintainable, and scalable. Each component can be upgraded or replaced independently.
