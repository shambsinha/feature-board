import logging
import os
from flask import Flask, jsonify, request, session
from flask_cors import CORS
from flask_session import Session as FlaskSession
from flasgger import Swagger
from models import init_db
from routes.feature_requests import feature_request_bp
from routes.users import user_bp
from routes.votes import vote_bp
from routes.auth import auth_bp
from routes.comments import comment_bp
from routes.analytics import analytics_bp

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def create_app():
    app = Flask(__name__)
    CORS(app, supports_credentials=True)
    
    DATABASE_URL = 'postgresql://neondb_owner:npg_NBF3wXfZg2Pz@ep-fancy-unit-ame1dy0a-pooler.c-5.us-east-1.aws.neon.tech/neondb?sslmode=require&channel_binding=require'
    
    app.config['SQLALCHEMY_DATABASE_URI'] = DATABASE_URL
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    app.config['SECRET_KEY'] = 'your-secret-key-change-in-production'
    
    # Create session directory if it doesn't exist
    session_dir = os.path.join(os.path.dirname(__file__), 'flask_session')
    if not os.path.exists(session_dir):
        os.makedirs(session_dir)
    
    app.config['SESSION_TYPE'] = 'filesystem'
    app.config['SESSION_FILE_DIR'] = session_dir
    app.config['SESSION_COOKIE_SAMESITE'] = 'Lax'
    app.config['SESSION_COOKIE_SECURE'] = False
    
    FlaskSession(app)
    
    Session = init_db(DATABASE_URL)
    app.config['SESSION_DB'] = Session
    
    # Ensure database schema is up to date
    from sqlalchemy import text
    try:
        with Session() as session:
            # Check if password_hash column exists in users table
            result = session.execute(text("""
                SELECT column_name 
                FROM information_schema.columns 
                WHERE table_name = 'users' AND column_name = 'password_hash'
            """))
            if result.fetchone() is None:
                logger.info("Adding password_hash column to users table")
                session.execute(text("""
                    ALTER TABLE users ADD COLUMN password_hash VARCHAR(255)
                """))
                session.commit()
                logger.info("password_hash column added successfully")
    except Exception as e:
        logger.warning(f"Schema migration check: {e}")
    
    # Swagger API Documentation
    swagger_config = {
        "headers": [],
        "specs": [
            {
                "endpoint": 'apispec',
                "route": '/apispec.json',
                "rule_filter": lambda rule: True,
                "model_filter": lambda tag: True,
            }
        ],
        "static_url_path": "/flasgger_static",
        "swagger_ui": True,
        "specs_route": "/api/docs"
    }
    swagger = Swagger(app, config=swagger_config)
    
    app.register_blueprint(auth_bp, url_prefix='/api/auth')
    app.register_blueprint(feature_request_bp, url_prefix='/api/feature-requests')
    app.register_blueprint(user_bp, url_prefix='/api/users')
    app.register_blueprint(vote_bp, url_prefix='/api/votes')
    app.register_blueprint(comment_bp, url_prefix='/api/comments')
    app.register_blueprint(analytics_bp, url_prefix='/api/analytics')
    
    @app.errorhandler(400)
    def bad_request(error):
        logger.error(f"Bad request: {error}")
        return jsonify({"error": str(error)}), 400
    
    @app.errorhandler(404)
    def not_found(error):
        logger.error(f"Not found: {error}")
        return jsonify({"error": "Resource not found"}), 404
    
    @app.errorhandler(500)
    def internal_error(error):
        logger.error(f"Internal server error: {error}", exc_info=True)
        return jsonify({"error": "Internal server error"}), 500
    
    @app.before_request
    def log_request():
        logger.info(f"Request: {request.method} {request.path}")
    
    return app

if __name__ == '__main__':
    app = create_app()
    logger.info("Starting FeatureBoard API server")
    app.run(debug=True, port=5000)
