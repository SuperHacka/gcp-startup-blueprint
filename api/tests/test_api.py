"""Tests for main API endpoints."""
import pytest
from flask import json


class TestAPIEndpoints:
    """Test main API endpoints."""
    
    def test_home_endpoint(self, client):
        """Test root endpoint."""
        response = client.get("/")
        assert response.status_code == 200
        
        data = json.loads(response.data)
        assert "message" in data
        assert "service" in data
        assert "revision" in data
    
    def test_ping_endpoint(self, client):
        """Test ping endpoint."""
        response = client.get("/ping")
        assert response.status_code == 200
        
        data = json.loads(response.data)
        assert "message" in data
        assert "status" in data
        assert data["status"] == "healthy"
        
        # Test with trailing slash
        response = client.get("/ping/")
        assert response.status_code == 200
