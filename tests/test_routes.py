import pytest
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import app
from models import db, Project

@pytest.fixture
def client():
    app.config["TESTING"] = True
    app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///:memory:"
    
    with app.test_client() as client:
        with app.app_context():
            db.create_all()
            yield client
            db.drop_all()

def test_get_all_projects_empty(client):
    """Test GET /api/v1/projects returns empty list initially"""
    response = client.get("/api/v1/projects")
    assert response.status_code == 200
    data = response.get_json()
    assert data["projects"] == []
    assert data["total"] == 0

def test_create_project(client):
    """Test POST /api/v1/projects creates a new project"""
    payload = {
        "title": "Test Project",
        "description": "A test project description",
        "imageUrl": "https://example.com/image.jpg",
        "tags": ["React", "Python"],
        "featured": True
    }
    response = client.post("/api/v1/projects", json=payload)
    assert response.status_code == 201
    data = response.get_json()
    assert data["title"] == "Test Project"
    assert "projectId" in data

def test_create_project_missing_title(client):
    """Test POST fails without required title"""
    payload = {"description": "Missing title"}
    response = client.post("/api/v1/projects", json=payload)
    assert response.status_code == 400

def test_get_single_project(client):
    """Test GET /api/v1/projects/:id returns correct project"""
    # Create first
    create_payload = {
        "title": "Test Project",
        "description": "Description"
    }
    create_response = client.post("/api/v1/projects", json=create_payload)
    project_id = create_response.get_json()["projectId"]
    
    # Fetch
    response = client.get(f"/api/v1/projects/{project_id}")
    assert response.status_code == 200
    assert response.get_json()["title"] == "Test Project"

def test_update_project(client):
    """Test PUT /api/v1/projects/:id updates project"""
    # Create
    create_payload = {"title": "Original", "description": "Original desc"}
    create_response = client.post("/api/v1/projects", json=create_payload)
    project_id = create_response.get_json()["projectId"]
    
    # Update
    update_payload = {"title": "Updated Title"}
    response = client.put(f"/api/v1/projects/{project_id}", json=update_payload)
    assert response.status_code == 200
    assert response.get_json()["title"] == "Updated Title"

def test_delete_project(client):
    """Test DELETE /api/v1/projects/:id deletes project"""
    # Create
    create_payload = {"title": "To Delete", "description": "Will be deleted"}
    create_response = client.post("/api/v1/projects", json=create_payload)
    project_id = create_response.get_json()["projectId"]
    
    # Delete
    response = client.delete(f"/api/v1/projects/{project_id}")
    assert response.status_code == 200
    
    # Verify gone
    get_response = client.get(f"/api/v1/projects/{project_id}")
    assert get_response.status_code == 404

def test_invalid_image_url(client):
    """Test POST rejects invalid image URLs"""
    payload = {
        "title": "Test",
        "description": "Test",
        "imageUrl": "not-a-valid-url"
    }
    response = client.post("/api/v1/projects", json=payload)
    assert response.status_code == 400
