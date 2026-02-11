"""Health check routes."""
from flask import Blueprint, jsonify
from services.health_service import HealthService

health_bp = Blueprint("health", __name__)
health_service = HealthService()


@health_bp.route("/healthz", methods=["GET"])
@health_bp.route("/healthz/", methods=["GET"])
def health_check():
    """Liveness probe - simple check if service is running."""
    return "OK", 200


@health_bp.route("/readyz", methods=["GET"])
@health_bp.route("/readyz/", methods=["GET"])
def readiness_check():
    """Readiness probe - check if service is ready to handle requests."""
    status = health_service.check_readiness()
    
    if status["ready"]:
        return jsonify(status), 200
    else:
        return jsonify(status), 503


@health_bp.route("/health", methods=["GET"])
@health_bp.route("/health/", methods=["GET"])
def detailed_health():
    """Detailed health information."""
    health_info = health_service.get_health_info()
    return jsonify(health_info), 200
