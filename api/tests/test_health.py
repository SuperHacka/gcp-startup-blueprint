"""Tests for health check endpoints."""
import pytest
from flask import json


class TestHealthEndpoints:
    """Test health check endpoints."""
    
    def test_health_check(self, client):
        """Test basic health check endpoint."""
        response = client.get("/healthz")
        assert response.status_code == 200
        assert response.data == b"OK"
        
        # Test with trailing slash
        response = client.get("/healthz/")
        assert response.status_code == 200
    
    def test_readiness_check(self, client):
        """Test readiness check endpoint."""
        response = client.get("/readyz")
        assert response.status_code == 200
        
        data = json.loads(response.data)
        assert "ready" in data
        assert data["ready"] is True
        assert "checks" in data
        assert "timestamp" in data
    
    def test_detailed_health(self, client):
        """Test detailed health endpoint."""
        response = client.get("/health")
        assert response.status_code == 200
        
        data = json.loads(response.data)
        assert data["status"] == "healthy"
        assert "environment" in data
        assert "service" in data
        assert "system" in data
        assert "timestamp" in data
        
        # Check system info
        assert "python_version" in data["system"]
        assert "platform" in data["system"]
        assert "uptime_seconds" in data["system"]
