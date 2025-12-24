"""Flask application factory"""

from flask import Flask
from .routes import api_bp
from ..utils.logger import get_logger
import config

logger = get_logger(__name__)


def create_app():
    """
    Create and configure Flask application
    
    Returns:
        Configured Flask app instance
    """
    app = Flask(__name__)
    
    # Configuration
    app.config['JSON_SORT_KEYS'] = False
    
    # Register blueprints
    app.register_blueprint(api_bp)
    
    logger.info("Flask application created successfully")
    
    return app
