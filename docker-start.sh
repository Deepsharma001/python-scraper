#!/bin/bash
# Quick Docker Start Script

echo "🐳 WithPoli Job Scraper - Docker Quick Start"
echo "============================================"
echo ""

# Check if Docker is installed
if ! command -v docker &> /dev/null; then
    echo "❌ Docker is not installed!"
    echo "Install Docker: https://docs.docker.com/get-docker/"
    exit 1
fi

# Check if docker-compose is installed
if ! command -v docker-compose &> /dev/null; then
    echo "❌ Docker Compose is not installed!"
    echo "Install Docker Compose: https://docs.docker.com/compose/install/"
    exit 1
fi

echo "✅ Docker is installed"
echo "✅ Docker Compose is installed"
echo ""

# Check if .env exists
if [ ! -f .env ]; then
    echo "📝 Creating .env file..."
    cp .env.example .env
    echo "⚠️  Please edit .env file with your credentials:"
    echo "   nano .env"
    echo ""
    read -p "Press Enter after editing .env file..."
fi

echo ""
echo "🏗️  Building Docker images..."
docker-compose build

echo ""
echo "🚀 Starting services..."
docker-compose up -d

echo ""
echo "⏳ Waiting for services to be ready..."
sleep 5

echo ""
echo "✅ Services started!"
echo ""
echo "📊 Service Status:"
docker-compose ps

echo ""
echo "🌐 API is available at: http://localhost:5000"
echo ""
echo "📖 Quick Commands:"
echo "   View logs:        docker-compose logs -f"
echo "   Stop services:    docker-compose down"
echo "   Run CLI scraper:  docker-compose --profile cli run --rm scraper-cli"
echo ""
echo "🧪 Test the API:"
echo "   curl http://localhost:5000/health"
echo ""
echo "📚 Full documentation: See DOCKER_GUIDE.md"
echo ""
