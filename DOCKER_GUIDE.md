# 🐳 Docker Deployment Guide

Complete guide for running WithPoli Job Scraper in Docker containers.

---

## 📋 Prerequisites

- Docker installed (version 20.10+)
- Docker Compose installed (version 2.0+)
- 4GB RAM minimum
- Internet connection for pulling images

### Install Docker (if not installed)

**Ubuntu/Debian:**
```bash
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh
sudo usermod -aG docker $USER
```

**Verify installation:**
```bash
docker --version
docker-compose --version
```

---

## 🚀 Quick Start

### 1. Build and Run API Server with MongoDB

```bash
# Build and start all services
docker-compose up -d

# View logs
docker-compose logs -f

# Stop services
docker-compose down
```

The API will be available at: `http://localhost:5000`

### 2. Run CLI Scraper (One-time)

```bash
# Run scraper and exit
docker-compose --profile cli run --rm scraper-cli

# Run with custom parameters
docker-compose --profile cli run --rm scraper-cli \
  python run_scraper.py --max-jobs 50 --headless
```

---

## 📦 Docker Services

### Service Overview

| Service | Port | Description |
|---------|------|-------------|
| `scraper-api` | 5000 | Flask REST API server |
| `mongodb` | 27017 | MongoDB database |
| `scraper-cli` | - | CLI scraper (on-demand) |

### Architecture

```
┌─────────────────────────────────────────┐
│          Docker Network                 │
│                                         │
│  ┌──────────────┐   ┌──────────────┐  │
│  │  scraper-api │   │   mongodb    │  │
│  │  (Flask)     │──▶│  (Database)  │  │
│  │  Port: 5000  │   │  Port: 27017 │  │
│  └──────────────┘   └──────────────┘  │
│         │                               │
│         ▼                               │
│  ┌──────────────┐                      │
│  │ scraper-cli  │                      │
│  │ (On-demand)  │                      │
│  └──────────────┘                      │
└─────────────────────────────────────────┘
         │
         ▼
   Host Volumes
   (data/, logs/)
```

---

## 🔧 Configuration

### Environment Variables

Edit your `.env` file:

```env
# WithPoli Credentials
WITHPOLI_EMAIL=your_email@example.com
WITHPOLI_PASSWORD=your_password

# These are set automatically in docker-compose.yml
MONGODB_HOST=mongodb
SCRAPER_HEADLESS=True
```

### Custom Configuration

Edit `docker-compose.yml` to customize:

```yaml
environment:
  - DEFAULT_MAX_JOBS=50        # Change default jobs
  - SCRAPER_IMPLICIT_WAIT=30   # Increase wait time
  - FLASK_DEBUG=True           # Enable debug mode
```

---

## 📖 Usage Examples

### API Server

**Start the API server:**
```bash
docker-compose up -d scraper-api mongodb
```

**Test the API:**
```bash
# Health check
curl http://localhost:5000/health

# Trigger scraping
curl -X POST http://localhost:5000/scrape-withpoli \
  -H "Content-Type: application/json" \
  -d '{"max_jobs": 10}'

# Get jobs
curl http://localhost:5000/jobs

# Download files
curl -O http://localhost:5000/download/json
```

### CLI Scraper

**Run scraper once:**
```bash
# Default (20 jobs)
docker-compose --profile cli run --rm scraper-cli

# Custom number of jobs
docker-compose --profile cli run --rm scraper-cli \
  python run_scraper.py --max-jobs 50 --headless

# Skip MongoDB
docker-compose --profile cli run --rm scraper-cli \
  python run_scraper.py --max-jobs 10 --headless --no-mongodb
```

### Scheduled Scraping (Cron)

**Add to crontab:**
```bash
# Run every day at 2 AM
0 2 * * * cd /home/deepak/Desktop/scrper && docker-compose --profile cli run --rm scraper-cli > /dev/null 2>&1
```

---

## 🗂️ Data Persistence

### Volumes

Data is persisted using Docker volumes:

```yaml
volumes:
  - ./data:/app/data      # JSON/CSV files
  - ./logs:/app/logs      # Log files
  - mongodb_data:/data/db # MongoDB data
```

### Access Data

**From host:**
```bash
# View JSON
cat data/withpoli_jobs.json

# View logs
tail -f logs/scraper_*.log
```

**From container:**
```bash
# Execute command in running container
docker exec -it withpoli-scraper-api ls -la /app/data

# Open shell in container
docker exec -it withpoli-scraper-api /bin/bash
```

---

## 🐛 Debugging

### View Logs

```bash
# All services
docker-compose logs -f

# Specific service
docker-compose logs -f scraper-api
docker-compose logs -f mongodb

# Last 100 lines
docker-compose logs --tail=100 scraper-api
```

### Check Container Status

```bash
# List running containers
docker-compose ps

# Inspect container
docker inspect withpoli-scraper-api

# Check resource usage
docker stats withpoli-scraper-api
```

### Access Container Shell

```bash
# API container
docker exec -it withpoli-scraper-api /bin/bash

# MongoDB container
docker exec -it withpoli-mongodb mongosh
```

### Common Issues

**Issue: Container exits immediately**
```bash
# Check logs for errors
docker-compose logs scraper-api

# Check if ports are available
netstat -tuln | grep 5000
```

**Issue: Chrome/ChromeDriver errors**
```bash
# Rebuild image with latest Chrome
docker-compose build --no-cache scraper-api
```

**Issue: MongoDB connection failed**
```bash
# Check MongoDB is running
docker-compose ps mongodb

# Check MongoDB logs
docker-compose logs mongodb
```

---

## 🔄 Maintenance

### Update Application

```bash
# Pull latest code
git pull

# Rebuild and restart
docker-compose down
docker-compose build --no-cache
docker-compose up -d
```

### Backup Data

```bash
# Backup JSON/CSV files
tar -czf backup_$(date +%Y%m%d).tar.gz data/

# Backup MongoDB
docker exec withpoli-mongodb mongodump \
  --db flask_db \
  --out /tmp/backup

docker cp withpoli-mongodb:/tmp/backup ./mongodb_backup
```

### Clean Up

```bash
# Stop and remove containers
docker-compose down

# Remove volumes (WARNING: deletes all data)
docker-compose down -v

# Remove images
docker rmi withpoli-scraper-api

# Clean up system
docker system prune -a
```

---

## 🚀 Production Deployment

### Docker Swarm

```bash
# Initialize swarm
docker swarm init

# Deploy stack
docker stack deploy -c docker-compose.yml scraper

# List services
docker service ls

# Scale API
docker service scale scraper_scraper-api=3
```

### Kubernetes

See `k8s/` directory for Kubernetes manifests (coming soon).

### Cloud Deployment

**AWS ECS:**
```bash
# Push image to ECR
aws ecr get-login-password | docker login --username AWS --password-stdin <ecr-url>
docker tag withpoli-scraper-api:latest <ecr-url>/withpoli-scraper-api:latest
docker push <ecr-url>/withpoli-scraper-api:latest
```

**Google Cloud Run:**
```bash
# Build and deploy
gcloud builds submit --tag gcr.io/PROJECT-ID/withpoli-scraper-api
gcloud run deploy --image gcr.io/PROJECT-ID/withpoli-scraper-api --platform managed
```

---

## 📊 Monitoring

### Health Checks

```bash
# Check API health
curl http://localhost:5000/health

# Check MongoDB health
docker exec withpoli-mongodb mongosh --eval "db.adminCommand('ping')"
```

### Resource Monitoring

```bash
# Real-time stats
docker stats withpoli-scraper-api withpoli-mongodb

# Resource limits (add to docker-compose.yml)
deploy:
  resources:
    limits:
      cpus: '2'
      memory: 4G
    reservations:
      memory: 2G
```

---

## 🔒 Security Best Practices

1. **Use secrets for credentials:**
```yaml
secrets:
  withpoli_credentials:
    file: ./secrets/credentials.txt
```

2. **Run as non-root user:**
```dockerfile
RUN useradd -m -u 1000 scraper
USER scraper
```

3. **Enable firewall:**
```bash
# Allow only necessary ports
ufw allow 5000/tcp
ufw enable
```

4. **Use HTTPS in production:**
- Add nginx reverse proxy
- Use Let's Encrypt SSL certificates

---

## 📝 Docker Commands Cheat Sheet

```bash
# Build
docker-compose build
docker-compose build --no-cache

# Start
docker-compose up -d
docker-compose up -d scraper-api

# Stop
docker-compose stop
docker-compose down

# Logs
docker-compose logs -f
docker-compose logs --tail=100 scraper-api

# Execute commands
docker-compose exec scraper-api bash
docker-compose run --rm scraper-cli python run_scraper.py

# Clean up
docker-compose down -v
docker system prune -a
```

---

## 🎯 Performance Tuning

### Optimize Build Time

```dockerfile
# Use multi-stage builds
FROM python:3.11-slim as builder
# Build dependencies
FROM python:3.11-slim
COPY --from=builder /usr/local/lib/python3.11/site-packages /usr/local/lib/python3.11/site-packages
```

### Reduce Image Size

```bash
# Check image size
docker images | grep withpoli

# Optimize layers
# - Combine RUN commands
# - Remove unnecessary files
# - Use .dockerignore
```

### Improve Scraping Speed

```yaml
environment:
  - SCRAPER_IMPLICIT_WAIT=10  # Reduce if pages load fast
  - DEFAULT_MAX_JOBS=100      # Increase batch size
```

---

## ❓ FAQ

**Q: Can I run without MongoDB?**
A: Yes, use `--no-mongodb` flag with CLI or don't start mongodb service.

**Q: How do I update Chrome in the container?**
A: Rebuild the image: `docker-compose build --no-cache`

**Q: Can I run multiple scrapers simultaneously?**
A: Yes, scale the service: `docker-compose up -d --scale scraper-api=3`

**Q: How do I use a different port?**
A: Edit `docker-compose.yml`: Change `"5000:5000"` to `"8080:5000"`

---

## 🆘 Support

- Check logs: `docker-compose logs -f`
- Review [README.md](README.md) for general help
- Check [ARCHITECTURE.md](ARCHITECTURE.md) for technical details

---

**Version**: 2.0.0  
**Docker Support**: Added December 24, 2025

🐳 Happy Dockerizing!
