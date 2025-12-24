"""API routes for the Flask application"""

from flask import Blueprint, jsonify, request, send_file
from .services import ScraperService
from ..utils.logger import get_logger
import os

logger = get_logger(__name__)

# Create blueprint
api_bp = Blueprint('api', __name__)

# Initialize service
scraper_service = ScraperService()


@api_bp.route('/')
def index():
    """API documentation endpoint"""
    return jsonify({
        'message': 'WithPoli Job Scraper API',
        'version': '2.0.0',
        'endpoints': {
            'GET /': 'API documentation',
            'POST /scrape-withpoli': 'Start scraping jobs',
            'GET /scrape-withpoli': 'Get scraper information',
            'GET /jobs': 'Get jobs from storage',
            'GET /download/json': 'Download JSON file',
            'GET /download/csv': 'Download CSV file'
        }
    })


@api_bp.route('/scrape-withpoli', methods=['GET', 'POST'])
def scrape_withpoli():
    """Endpoint to trigger WithPoli scraper"""
    
    if request.method == 'POST':
        # Get parameters from request
        data = request.get_json() or {}
        email = data.get('email')
        password = data.get('password')
        max_jobs = data.get('max_jobs', 20)
        
        try:
            max_jobs = int(max_jobs)
        except (ValueError, TypeError):
            return jsonify({
                'status': 'error',
                'message': 'Invalid max_jobs parameter'
            }), 400
        
        logger.info(f"API: Scrape request for {max_jobs} jobs")
        
        # Call service
        result = scraper_service.scrape_withpoli(
            email=email,
            password=password,
            max_jobs=max_jobs
        )
        
        if result['status'] == 'error':
            return jsonify(result), 500
        
        return jsonify(result)
    
    else:
        # GET request - return instructions
        return jsonify({
            'message': 'Trigger WithPoli scraper',
            'method': 'POST',
            'parameters': {
                'email': 'Login email (optional, uses default from config)',
                'password': 'Login password (optional, uses default from config)',
                'max_jobs': 'Maximum jobs to scrape (default: 20)'
            },
            'example': {
                'email': 'your@email.com',
                'password': 'your_password',
                'max_jobs': 20
            },
            'note': 'Leave body empty to use default credentials from config'
        })


@api_bp.route('/jobs', methods=['GET'])
def get_jobs():
    """Endpoint to retrieve scraped jobs"""
    
    # Get source parameter
    source = request.args.get('source', 'json')
    
    logger.info(f"API: Get jobs from {source}")
    
    # Call service
    result = scraper_service.get_jobs(source=source)
    
    if result['status'] == 'error':
        return jsonify(result), 404 if 'not found' in result['message'].lower() else 500
    
    return jsonify(result)


@api_bp.route('/download/json', methods=['GET'])
def download_json():
    """Endpoint to download JSON file"""
    try:
        file_path = scraper_service.get_file_path('json')
        
        if not file_path.exists():
            return jsonify({
                'status': 'error',
                'message': 'JSON file not found. Please run the scraper first.'
            }), 404
        
        logger.info(f"API: Downloading JSON file: {file_path}")
        return send_file(
            file_path,
            as_attachment=True,
            download_name='withpoli_jobs.json',
            mimetype='application/json'
        )
    
    except Exception as e:
        logger.error(f"Error downloading JSON: {str(e)}")
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500


@api_bp.route('/download/csv', methods=['GET'])
def download_csv():
    """Endpoint to download CSV file"""
    try:
        file_path = scraper_service.get_file_path('csv')
        
        if not file_path.exists():
            return jsonify({
                'status': 'error',
                'message': 'CSV file not found. Please run the scraper first.'
            }), 404
        
        logger.info(f"API: Downloading CSV file: {file_path}")
        return send_file(
            file_path,
            as_attachment=True,
            download_name='withpoli_jobs.csv',
            mimetype='text/csv'
        )
    
    except Exception as e:
        logger.error(f"Error downloading CSV: {str(e)}")
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500


@api_bp.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'service': 'WithPoli Job Scraper API'
    })
