#!/usr/bin/env python3
"""
Command-line interface for the scraper
"""

import argparse
from src.scrapers.withpoli_scraper import WithPoliScraper
from src.storage.json_repository import JSONRepository
from src.storage.csv_repository import CSVRepository
from src.storage.mongodb_repository import MongoDBRepository
from src.utils.logger import get_logger
import config

logger = get_logger(__name__)


def main():
    """Main CLI function"""
    parser = argparse.ArgumentParser(
        description='WithPoli Job Scraper - Command Line Interface'
    )
    
    parser.add_argument(
        '--max-jobs',
        type=int,
        default=config.DEFAULT_MAX_JOBS,
        help=f'Maximum number of jobs to scrape (default: {config.DEFAULT_MAX_JOBS})'
    )
    
    parser.add_argument(
        '--email',
        type=str,
        help='Login email (optional, uses config default)'
    )
    
    parser.add_argument(
        '--password',
        type=str,
        help='Login password (optional, uses config default)'
    )
    
    parser.add_argument(
        '--headless',
        action='store_true',
        help='Run browser in headless mode'
    )
    
    parser.add_argument(
        '--no-json',
        action='store_true',
        help='Do not save to JSON file'
    )
    
    parser.add_argument(
        '--no-csv',
        action='store_true',
        help='Do not save to CSV file'
    )
    
    parser.add_argument(
        '--no-mongodb',
        action='store_true',
        help='Do not save to MongoDB'
    )
    
    args = parser.parse_args()
    
    print("=" * 70)
    print("WithPoli Job Scraper - CLI")
    print("=" * 70)
    print(f"Max jobs: {args.max_jobs}")
    print(f"Headless mode: {args.headless}")
    print("-" * 70)
    
    try:
        # Create scraper
        scraper = WithPoliScraper(
            email=args.email,
            password=args.password,
            headless=args.headless
        )
        
        # Scrape jobs
        logger.info("Starting scrape...")
        jobs = scraper.scrape(max_items=args.max_jobs)
        
        # Cleanup
        scraper.cleanup()
        
        if not jobs:
            print("\n❌ No jobs scraped")
            return
        
        print(f"\n✅ Successfully scraped {len(jobs)} jobs!")
        
        # Save to storage
        saved_to = []
        
        if not args.no_json:
            json_repo = JSONRepository(config.DEFAULT_JSON_FILE)
            if json_repo.save(jobs):
                saved_to.append(f"JSON: {config.DEFAULT_JSON_FILE}")
        
        if not args.no_csv:
            csv_repo = CSVRepository(config.DEFAULT_CSV_FILE)
            if csv_repo.save(jobs):
                saved_to.append(f"CSV: {config.DEFAULT_CSV_FILE}")
        
        if not args.no_mongodb:
            try:
                mongodb_repo = MongoDBRepository()
                if mongodb_repo.save(jobs):
                    saved_to.append("MongoDB")
                mongodb_repo.close()
            except Exception as e:
                logger.warning(f"MongoDB save failed: {str(e)}")
        
        if saved_to:
            print("\nData saved to:")
            for location in saved_to:
                print(f"  - {location}")
        
        # Show sample data
        print("\n" + "=" * 70)
        print("SAMPLE DATA (First Job):")
        print("=" * 70)
        if len(jobs) > 0:
            first_job = jobs[0]
            for key, value in first_job.items():
                if key == 'job_description':
                    desc = str(value)[:200] + "..." if len(str(value)) > 200 else value
                    print(f"{key}: {desc}")
                else:
                    print(f"{key}: {value}")
        
        print("\n" + "=" * 70)
        print("Scraping completed successfully!")
        print("=" * 70)
        
    except KeyboardInterrupt:
        print("\n\n⚠️  Scraping interrupted by user")
        logger.info("Scraping interrupted by user")
    except Exception as e:
        print(f"\n❌ Error: {str(e)}")
        logger.error(f"CLI error: {str(e)}")
        raise


if __name__ == '__main__':
    main()
