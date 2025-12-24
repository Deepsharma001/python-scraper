.PHONY: help setup install run test clean docker-build docker-up docker-down docker-logs lint format

# Default target
help:
	@echo "════════════════════════════════════════════════════════════════"
	@echo "  WithPoli Job Scraper - Makefile Commands"
	@echo "════════════════════════════════════════════════════════════════"
	@echo ""
	@echo "Setup & Installation:"
	@echo "  make setup          - Complete project setup (venv + dependencies)"
	@echo "  make install        - Install Python dependencies"
	@echo "  make install-dev    - Install development dependencies"
	@echo ""
	@echo "Running Scraper:"
	@echo "  make run            - Run scraper (5 jobs, headless)"
	@echo "  make run-10         - Run scraper (10 jobs)"
	@echo "  make run-full       - Run scraper (20 jobs)"
	@echo "  make run-visible    - Run with visible browser"
	@echo "  make run-api        - Start Flask API server"
	@echo ""
	@echo "Docker Commands:"
	@echo "  make docker-build   - Build Docker images"
	@echo "  make docker-up      - Start Docker containers"
	@echo "  make docker-down    - Stop Docker containers"
	@echo "  make docker-logs    - View Docker logs"
	@echo "  make docker-scrape  - Run scraper in Docker"
	@echo "  make docker-clean   - Remove Docker containers and images"
	@echo ""
	@echo "Testing & Quality:"
	@echo "  make test           - Run tests"
	@echo "  make lint           - Run linting checks"
	@echo "  make format         - Format code with black"
	@echo ""
	@echo "Maintenance:"
	@echo "  make clean          - Clean temporary files"
	@echo "  make clean-data     - Clean scraped data files"
	@echo "  make clean-logs     - Clean log files"
	@echo "  make clean-all      - Clean everything"
	@echo ""
	@echo "Database:"
	@echo "  make mongo-start    - Start MongoDB"
	@echo "  make mongo-stop     - Stop MongoDB"
	@echo "  make mongo-clean    - Clear MongoDB data"
	@echo ""
	@echo "════════════════════════════════════════════════════════════════"

# Setup and Installation
setup:
	@echo "🚀 Setting up project..."
	chmod +x setup.sh
	./setup.sh

install:
	@echo "📦 Installing dependencies..."
	pip install -r requirements.txt

install-dev:
	@echo "📦 Installing dev dependencies..."
	pip install -r requirements.txt
	pip install black flake8 pytest pytest-cov

# Running Scraper
run:
	@echo "▶️  Running scraper (5 jobs, headless)..."
	python run_scraper.py --max-jobs 5 --headless

run-10:
	@echo "▶️  Running scraper (10 jobs, headless)..."
	python run_scraper.py --max-jobs 10 --headless

run-full:
	@echo "▶️  Running scraper (20 jobs, headless)..."
	python run_scraper.py --max-jobs 20 --headless

run-visible:
	@echo "▶️  Running scraper with visible browser..."
	python run_scraper.py --max-jobs 5

run-api:
	@echo "🌐 Starting Flask API server..."
	python app.py

# Docker Commands
docker-build:
	@echo "🐳 Building Docker images..."
	docker-compose build

docker-up:
	@echo "🐳 Starting Docker containers..."
	docker-compose up -d
	@echo "✅ Containers started!"
	@echo "API: http://localhost:5000"
	@echo "MongoDB: mongodb://localhost:27017"

docker-down:
	@echo "🛑 Stopping Docker containers..."
	docker-compose down

docker-logs:
	@echo "📋 Viewing Docker logs..."
	docker-compose logs -f

docker-scrape:
	@echo "🐳 Running scraper in Docker..."
	docker-compose --profile cli run --rm scraper-cli

docker-clean:
	@echo "🧹 Cleaning Docker resources..."
	docker-compose down -v
	docker system prune -f

# Testing
test:
	@echo "🧪 Running tests..."
	python -m pytest tests/ -v

test-cov:
	@echo "🧪 Running tests with coverage..."
	python -m pytest tests/ -v --cov=src --cov-report=html

# Code Quality
lint:
	@echo "🔍 Running linting..."
	flake8 src/ --max-line-length=100 --ignore=E203,W503

format:
	@echo "✨ Formatting code..."
	black src/ tests/ --line-length=100

format-check:
	@echo "🔍 Checking code format..."
	black src/ tests/ --check --line-length=100

# Cleaning
clean:
	@echo "🧹 Cleaning temporary files..."
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete
	find . -type f -name "*.pyo" -delete
	find . -type f -name "*.egg-info" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name ".pytest_cache" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name ".coverage" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name "htmlcov" -exec rm -rf {} + 2>/dev/null || true
	rm -f data/page_debug.html data/job_detail_page.html 2>/dev/null || true

clean-data:
	@echo "🧹 Cleaning scraped data..."
	rm -f data/withpoli_jobs*.json data/withpoli_jobs*.csv 2>/dev/null || true

clean-logs:
	@echo "🧹 Cleaning log files..."
	rm -f logs/*.log 2>/dev/null || true

clean-all: clean clean-data clean-logs
	@echo "✨ All cleaned!"

# MongoDB
mongo-start:
	@echo "🍃 Starting MongoDB..."
	docker-compose up -d mongodb

mongo-stop:
	@echo "🛑 Stopping MongoDB..."
	docker-compose stop mongodb

mongo-clean:
	@echo "🧹 Cleaning MongoDB data..."
	docker-compose exec mongodb mongosh flask_db --eval "db.withpoli_jobs.deleteMany({})"

# View Data
view-json:
	@echo "📄 Viewing JSON data..."
	cat data/withpoli_jobs.json | python -m json.tool | less

view-csv:
	@echo "📄 Viewing CSV data..."
	cat data/withpoli_jobs.csv | column -t -s ',' | less

count-jobs:
	@echo "📊 Counting scraped jobs..."
	@echo -n "JSON: "
	@cat data/withpoli_jobs.json 2>/dev/null | python -c "import sys, json; print(len(json.load(sys.stdin)))" || echo "0"
	@echo -n "CSV: "
	@cat data/withpoli_jobs.csv 2>/dev/null | tail -n +2 | wc -l || echo "0"

# Environment
env-check:
	@echo "🔍 Checking environment..."
	@echo "Python: $$(python --version)"
	@echo "Pip: $$(pip --version)"
	@echo "Docker: $$(docker --version 2>/dev/null || echo 'Not installed')"
	@echo "Docker Compose: $$(docker-compose --version 2>/dev/null || echo 'Not installed')"

env-create:
	@echo "🐍 Creating virtual environment..."
	python -m venv venv
	@echo "✅ Virtual environment created!"
	@echo "Activate with: source venv/bin/activate"

# Quick Start
quick-start:
	@echo "🚀 Quick Start..."
	make setup
	make run

# Status
status:
	@echo "📊 Project Status"
	@echo "════════════════════════════════════════"
	@echo -n "Jobs scraped: "
	@make count-jobs 2>/dev/null || echo "No data"
	@echo "════════════════════════════════════════"
	@echo "Files:"
	@ls -lh data/ 2>/dev/null | grep -E '\.json|\.csv' || echo "No data files"
	@echo "════════════════════════════════════════"
	@echo "Docker containers:"
	@docker-compose ps 2>/dev/null || echo "Docker not running"
