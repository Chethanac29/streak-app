import os
import logging
from dotenv import load_dotenv
from flask import Flask, jsonify, request
from flask_cors import CORS
from flask_jwt_extended import JWTManager
from config import config
from models import db, Badge
from routes.auth import auth_bp
from routes.tasks import tasks_bp
from routes.notes import notes_bp
from utils.badges import initialize_badges

# Configure logging
logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Load environment variables from .env file
load_dotenv()

def create_app(config_name=None):
    """Application factory"""
    if config_name is None:
        config_name = os.getenv('FLASK_ENV', 'development')
    
    app = Flask(__name__)
    app.config.from_object(config[config_name])
    app.url_map.strict_slashes = False  # Don't redirect on trailing slashes
    
    logger.info(f"Starting app with config: {config_name}")
    
    # Initialize extensions
    db.init_app(app)
    # Allow CORS from any origin in development for mobile testing
    CORS(app, 
         resources={r"/api/*": {
             "origins": "*",
             "methods": ["GET", "POST", "PUT", "DELETE", "OPTIONS"],
             "allow_headers": ["Content-Type", "Authorization"],
             "expose_headers": ["Content-Type"],
             "supports_credentials": True,
             "max_age": 3600
         }},
         supports_credentials=True)
    jwt = JWTManager(app)
    
    # Register blueprints
    app.register_blueprint(auth_bp)
    app.register_blueprint(tasks_bp)
    app.register_blueprint(notes_bp)
    
    # Request logging middleware
    @app.before_request
    def log_request():
        origin = request.headers.get('Origin', 'No Origin header')
        logger.info(f"Incoming Request: {request.method} {request.path}")
        logger.info(f"Origin: {origin}")
        if request.method in ['POST', 'PUT']:
            try:
                logger.info(f"Body: {request.get_json()}")
            except:
                logger.info(f"Body: (could not parse)")
        # Store request start time for timing
        request.start_time = __import__('time').time()
    
    @app.after_request
    def log_response(response):
        if hasattr(request, 'start_time'):
            elapsed = (__import__('time').time() - request.start_time) * 1000  # Convert to ms
            logger.info(f"Response: {response.status_code} for {request.method} {request.path} ({elapsed:.2f}ms)")
            if elapsed > 1000:  # Log slow requests (>1 second)
                logger.warning(f"SLOW REQUEST: {request.method} {request.path} took {elapsed:.2f}ms")
        return response
    
    # Health check endpoint - responds immediately
    @app.route('/api/health', methods=['GET'])
    def health():
        return jsonify({'status': 'healthy', 'timestamp': str(__import__('datetime').datetime.utcnow())}), 200
    
    # Ping endpoint for connection testing
    @app.route('/api/ping', methods=['GET'])
    def ping():
        return jsonify({'message': 'pong'}), 200
    
    # JWT error handlers
    @app.errorhandler(401)
    def unauthorized(e):
        logger.error(f"Unauthorized error: {str(e)}")
        return jsonify({'error': 'Unauthorized'}), 401
    
    @app.errorhandler(403)
    def forbidden(e):
        logger.error(f"Forbidden error: {str(e)}")
        return jsonify({'error': 'Forbidden'}), 403
    
    # Error handlers
    @app.errorhandler(404)
    def not_found(e):
        logger.error(f"Not found error: {str(e)}")
        return jsonify({'error': 'Not found'}), 404
    
    @app.errorhandler(422)
    def unprocessable_entity(e):
        logger.error(f"Unprocessable entity error: {str(e)}")
        logger.error(f"Path: {request.path}, Method: {request.method}")
        logger.error(f"Full error: {e}")
        import traceback
        logger.error(traceback.format_exc())
        return jsonify({'error': str(e)}), 422
    
    @app.errorhandler(500)
    def internal_error(e):
        logger.error(f"Internal server error: {str(e)}")
        import traceback
        logger.error(traceback.format_exc())
        db.session.rollback()
        return jsonify({'error': 'Internal server error'}), 500
    
    # JWT custom error handlers
    @jwt.invalid_token_loader
    def invalid_token_callback(e):
        logger.error(f"Invalid token: {str(e)}")
        return jsonify({'error': 'Invalid token'}), 401
    
    @jwt.unauthorized_loader
    def missing_token_callback(e):
        logger.error(f"Missing token: {str(e)}")
        return jsonify({'error': 'Missing authorization token'}), 401
    
    @jwt.expired_token_loader
    def expired_token_callback(jwt_header, jwt_payload):
        logger.error(f"Token expired")
        return jsonify({'error': 'Token has expired'}), 401
    
    # Create database tables and initialize badges
    with app.app_context():
        try:
            logger.info("Initializing database...")
            db.create_all()
            logger.info("Database initialized")
            
            logger.info("Initializing badges...")
            initialize_badges()
            logger.info("Badges initialized")
        except Exception as e:
            logger.error(f"Error during initialization: {str(e)}")
            import traceback
            logger.error(traceback.format_exc())
    
    return app

if __name__ == '__main__':
    app = create_app()
    logger.info("Starting Flask app on http://0.0.0.0:5000")
    app.run(debug=False, host='0.0.0.0', port=5000, threaded=True)
