"""Main API routes."""
from flask import Blueprint, jsonify
from config.settings import get_config

api_bp = Blueprint("api", __name__)
config = get_config()


@api_bp.route("/", methods=["GET"])
def home():
    """Root endpoint."""
    return jsonify({
        "message": f"Hello from Cloud Run ({config.ENV})",
        "service": config.K_SERVICE or "local",
        "revision": config.K_REVISION or "dev"
    }), 200


@api_bp.route("/ping", methods=["GET"])
@api_bp.route("/ping/", methods=["GET"])
def ping():
    """Ping endpoint for connectivity testing."""
    return jsonify({
        "message": f"Pong from {config.ENV}",
        "status": "healthy"
    }), 200
