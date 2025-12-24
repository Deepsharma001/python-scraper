from flask import Flask, jsonify, request, send_file
from withpoli_scraper import WithPoliScraper
import os
import json

app = Flask(__name__)


@app.route('/')
def index():
    return jsonify({
        'message': 'WithPoli Job Scraper API',
        'endpoints': {
            'POST /scrape-withpoli': 'Start scraping jobs',
            'GET /withpoli-jobs': 'Get jobs from JSON file',
            'GET /download-withpoli-json': 'Download JSON file'
        }
    })


@app.route('/scrape-withpoli', methods=['GET', 'POST'])
def scrape_withpoli():
    """Endpoint to trigger WithPoli scraper"""
    if request.method == 'POST':
        # Get credentials from request or use default
        data = request.get_json() or {}
        email = data.get('email', 'SHARMADEEP5212@GMAIL.COM')
        password = data.get('password', 'Deepak@1234')
        max_jobs = data.get('max_jobs', 20)
        
        try:
            # Run scraper
            scraper = WithPoliScraper(email, password)
            jobs = scraper.scrape_all_jobs(max_jobs=max_jobs)
            
            # Save to JSON only
            scraper.save_to_json('withpoli_jobs.json')
            
            return jsonify({
                'status': 'success',
                'message': f'Successfully scraped {len(jobs)} jobs',
                'jobs_count': len(jobs),
                'json_file': 'withpoli_jobs.json',
                'jobs': jobs
            })
        
        except Exception as e:
            return jsonify({
                'status': 'error',
                'message': str(e)
            }), 500
    
    else:
        # GET request - return simple form or instructions
        return jsonify({
            'message': 'Trigger WithPoli scraper',
            'method': 'POST',
            'default_credentials': 'Already configured',
            'optional_params': {
                'email': 'override default email',
                'password': 'override default password',
                'max_jobs': 20
            },
            'note': 'Leave body empty to use default credentials'
        })


@app.route('/withpoli-jobs', methods=['GET'])
def get_withpoli_jobs():
    """Endpoint to retrieve scraped WithPoli jobs from JSON file"""
    try:
        json_file = 'withpoli_jobs.json'
        if os.path.exists(json_file):
            with open(json_file, 'r', encoding='utf-8') as f:
                jobs = json.load(f)
            
            return jsonify({
                'status': 'success',
                'count': len(jobs),
                'jobs': jobs
            })
        else:
            return jsonify({
                'status': 'error',
                'message': 'No jobs data found. Please run the scraper first.'
            }), 404
    
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500


@app.route('/download-withpoli-json', methods=['GET'])
def download_withpoli_json():
    """Endpoint to download the JSON file"""
    try:
        json_file = 'withpoli_jobs.json'
        if os.path.exists(json_file):
            return send_file(
                json_file,
                mimetype='application/json',
                as_attachment=True,
                download_name='withpoli_jobs.json'
            )
        else:
            return jsonify({
                'status': 'error',
                'message': 'JSON file not found. Please run the scraper first.'
            }), 404
    
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500


if __name__ == "__main__":
    app.run(debug=True)
