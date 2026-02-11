"""Application configuration settings."""
import os
from typing import Optional


class Config:
    """Base configuration."""
    
    # Flask settings
    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-secret-key-change-in-prod")
    DEBUG = False
    TESTING = False
    
    # Server settings
    PORT = int(os.environ.get("PORT", 8080))
    HOST = os.environ.get("HOST", "0.0.0.0")
    
    # Environment
    ENV = os.environ.get("ENV", "development")
    
    # Logging
    LOG_LEVEL = os.environ.get("LOG_LEVEL", "INFO")
    
    # Cloud Run specific
    K_SERVICE = os.environ.get("K_SERVICE")  # Cloud Run service name
    K_REVISION = os.environ.get("K_REVISION")  # Cloud Run revision
    K_CONFIGURATION = os.environ.get("K_CONFIGURATION")  # Cloud Run config
    
    @classmethod
    def is_cloud_run(cls) -> bool:
        """Check if running in Cloud Run environment."""
        return cls.K_SERVICE is not None


class DevelopmentConfig(Config):
    """Development configuration."""
    DEBUG = True
    LOG_LEVEL = "DEBUG"


class ProductionConfig(Config):
    """Production configuration."""
    DEBUG = False
    LOG_LEVEL = "WARNING"


class TestingConfig(Config):
    """Testing configuration."""
    TESTING = True
    DEBUG = True


# Configuration mapping
config_by_name = {
    "development": DevelopmentConfig,
    "production": ProductionConfig,
    "testing": TestingConfig,
}


def get_config(env: Optional[str] = None) -> Config:
    """Get configuration based on environment."""
    if env is None:
        env = os.environ.get("ENV", "development")
    return config_by_name.get(env, DevelopmentConfig)
