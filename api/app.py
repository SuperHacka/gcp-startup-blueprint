"""Flask application factory."""
import logging
import sys
from flask import Flask
from config.settings import get_config
from routes.health import health_bp
from routes.api import api_bp


def create_app(env=None):
    """
    Application factory pattern.
    
    Args:
        env: Environment name (development, production, testing)
    
    Returns:
        Flask application instance
    """
    app = Flask(__name__)
    
    # Load configuration
    config = get_config(env)
    app.config.from_object(config)
    
    # Configure logging
    configure_logging(app, config)
    
    # Register blueprints
    app.register_blueprint(health_bp)
    app.register_blueprint(api_bp)
    
    # Log startup info
    app.logger.info(f"Application starting in {config.ENV} mode")
    if config.is_cloud_run():
        app.logger.info(f"Running on Cloud Run: {config.K_SERVICE}")
    
    return app


def configure_logging(app, config):
    """Configure application logging."""
    # Set log level
    log_level = getattr(logging, config.LOG_LEVEL, logging.INFO)
    
    # Configure handler
    handler = logging.StreamHandler(sys.stdout)
    handler.setLevel(log_level)
    
    # Set format
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    handler.setFormatter(formatter)
    
    # Apply to app logger
    app.logger.addHandler(handler)
    app.logger.setLevel(log_level)
    
    # Set werkzeug (Flask) logger to same level
    logging.getLogger('werkzeug').setLevel(log_level)


if __name__ == "__main__":
    import os
    app = create_app()
    port = int(os.environ.get("PORT", 8080))
    app.run(host="0.0.0.0", port=port)
