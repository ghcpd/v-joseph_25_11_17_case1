"""
Flask app factory and initialization.
"""
from flask import Flask, render_template
import logging
import os

def create_app():
    """Create and configure the Flask application."""
    # Get the absolute path to the project root
    project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    templates_path = os.path.join(project_root, 'templates')
    static_path = os.path.join(project_root, 'static')
    
    app = Flask(__name__, static_folder=static_path, template_folder=templates_path)
    
    # Configure logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    app.logger.info('Initializing Flask app for Inventory Management System')
    
    # Root route - serve HTML UI (MUST be before blueprint registration)
    @app.route('/')
    def index():
        return render_template('index.html')
    
    # Register blueprints
    from inventory.routes import api_bp, init_routes
    init_routes(app)
    app.register_blueprint(api_bp)
    
    # Error handlers
    @app.errorhandler(404)
    def not_found(error):
        return {'success': False, 'message': 'Endpoint not found'}, 404
    
    @app.errorhandler(500)
    def internal_error(error):
        app.logger.error(f'Internal server error: {error}')
        return {'success': False, 'message': 'Internal server error'}, 500
    
    return app
