#!/bin/bash
# API Examples for WithPoli Job Scraper v2.0

echo "==================================="
echo "WithPoli Job Scraper - API Examples"
echo "==================================="
echo ""

BASE_URL="http://localhost:5000"

echo "1. Health Check"
echo "---------------"
curl -s $BASE_URL/health | python3 -m json.tool
echo -e "\n"

echo "2. Get API Documentation"
echo "------------------------"
curl -s $BASE_URL/ | python3 -m json.tool
echo -e "\n"

echo "3. Trigger Scraper (5 jobs for testing)"
echo "----------------------------------------"
curl -s -X POST $BASE_URL/scrape-withpoli \
  -H "Content-Type: application/json" \
  -d '{"max_jobs": 5}' | python3 -m json.tool
echo -e "\n"

echo "4. Get Scraped Jobs"
echo "-------------------"
curl -s $BASE_URL/jobs | python3 -m json.tool | head -50
echo "... (truncated)"
echo -e "\n"

echo "5. Download JSON File"
echo "---------------------"
curl -s -O $BASE_URL/download/json
if [ -f "withpoli_jobs.json" ]; then
    echo "✅ JSON file downloaded successfully"
    ls -lh withpoli_jobs.json
else
    echo "❌ Download failed"
fi
echo -e "\n"

echo "6. Download CSV File"
echo "--------------------"
curl -s -O $BASE_URL/download/csv
if [ -f "withpoli_jobs.csv" ]; then
    echo "✅ CSV file downloaded successfully"
    ls -lh withpoli_jobs.csv
else
    echo "❌ Download failed"
fi
echo -e "\n"

echo "==================================="
echo "Examples completed!"
echo "==================================="
