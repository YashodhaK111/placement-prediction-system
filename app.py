import os
import secrets
import logging
from flask import Flask, render_template

# Configure Logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s"
)
logger = logging.getLogger("App")

def get_secret_key():
    """
    Implements a multi-tiered secure secret key resolution:
    1. Checks 'FLASK_SECRET_KEY' environment variable.
    2. Checks for a persisted 'secret_key.txt' file locally.
    3. Generates an ephemeral cryptographically secure random token, warning the developer.
    """
    if os.getenv("FLASK_SECRET_KEY"):
        logger.info("Using Flask secret key from environment variables.")
        return os.getenv("FLASK_SECRET_KEY")
        
    key_file_path = os.path.join(os.path.dirname(__file__), "secret_key.txt")
    if os.path.exists(key_file_path):
        try:
            with open(key_file_path, "r") as f:
                key = f.read().strip()
                if key:
                    logger.info("Using Flask secret key from local storage file.")
                    return key
        except Exception as e:
            logger.error(f"Error reading local secret key file: {e}")
            
    # Fallback to random token with warning
    logger.warning("No secret key found in ENV or secret_key.txt! Generating ephemeral secret key.")
    random_key = secrets.token_hex(32)
    
    # Try to write it locally to avoid losing session keys on server reloads
    try:
        with open(key_file_path, "w") as f:
            f.write(random_key)
        logger.info("Persisted newly generated secret key locally for session consistency.")
    except Exception as e:
        logger.error(f"Unable to persist secret key locally: {e}")
        
    return random_key

def create_app():
    app = Flask(__name__)
    
    # Security Configuration
    app.config["SECRET_KEY"] = get_secret_key()
    
    # Configure session cookie settings for security
    app.config["SESSION_COOKIE_HTTPONLY"] = True
    app.config["SESSION_COOKIE_SECURE"] = False  # Set to True in production with HTTPS
    app.config["SESSION_COOKIE_SAMESITE"] = "Lax"
    
    # Register blueprints
    from routes.prediction_routes import prediction_bp
    app.register_blueprint(prediction_bp)
    
    # Secure Custom Error Handlers
    @app.errorhandler(404)
    def page_not_found(e):
        return render_template("index.html", error_message="The requested page could not be found."), 404
        
    @app.errorhandler(500)
    def internal_server_error(e):
        logger.error(f"Internal server error: {e}", exc_info=True)
        return render_template("index.html", error_message="An unexpected system error occurred. Please try again later."), 500
        
    return app

app = create_app()

if __name__ == "__main__":
    # Secure configuration: bind to 127.0.0.1 (localhost) for local testing, never 0.0.0.0
    logger.info("Starting Placement Prediction Flask App on http://127.0.0.1:5005")
    app.run(host="127.0.0.1", port=5005, debug=True)
