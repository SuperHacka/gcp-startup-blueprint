"""Health check service."""
import platform
import sys
from datetime import datetime
from typing import Dict, Any
from config.settings import get_config


class HealthService:
    """Service for health checks and system information."""
    
    def __init__(self):
        self.config = get_config()
        self.start_time = datetime.utcnow()
    
    def check_readiness(self) -> Dict[str, Any]:
        """
        Check if the service is ready to accept requests.
        
        Returns:
            dict: Readiness status and details
        """
        # Add your custom readiness checks here
        # For example: database connectivity, external service availability, etc.
        
        ready = True
        checks = {
            "app": "ok",
            # Add more checks as needed:
            # "database": self._check_database(),
            # "cache": self._check_cache(),
        }
        
        return {
            "ready": ready,
            "checks": checks,
            "timestamp": datetime.utcnow().isoformat()
        }
    
    def get_health_info(self) -> Dict[str, Any]:
        """
        Get detailed health information.
        
        Returns:
            dict: Comprehensive health information
        """
        uptime = (datetime.utcnow() - self.start_time).total_seconds()
        
        return {
            "status": "healthy",
            "environment": self.config.ENV,
            "service": {
                "name": self.config.K_SERVICE or "local",
                "revision": self.config.K_REVISION or "dev",
                "configuration": self.config.K_CONFIGURATION,
            },
            "system": {
                "python_version": sys.version,
                "platform": platform.platform(),
                "uptime_seconds": uptime,
            },
            "timestamp": datetime.utcnow().isoformat()
        }
