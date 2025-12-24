#!/usr/bin/env python3
"""
Main entry point for the Flask API server
"""

from src.api.app import create_app
from src.utils.logger import get_logger
import config

logger = get_logger(__name__)


def main():
    """Start the Flask application"""
    logger.info("Starting WithPoli Job Scraper API...")
    logger.info(f"Configuration: Host={config.FLASK_HOST}, Port={config.FLASK_PORT}")
    
    app = create_app()
    
    try:
        app.run(
            host=config.FLASK_HOST,
            port=config.FLASK_PORT,
            debug=config.FLASK_DEBUG
        )
    except KeyboardInterrupt:
        logger.info("Server stopped by user")
    except Exception as e:
        logger.error(f"Server error: {str(e)}")
        raise


if __name__ == '__main__':
    main()
