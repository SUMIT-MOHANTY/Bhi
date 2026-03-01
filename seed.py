"""Seed script to populate sample portfolio projects"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import app
from models import db, Project
import uuid

SAMPLE_PROJECTS = [
    {
        "title": "E-Commerce Platform",
        "description": "Full-stack e-commerce solution with cart, checkout, and payment integration.",
        "imageUrl": "https://via.placeholder.com/800x400?text=E-Commerce",
        "demoUrl": "https://demo.example.com/ecommerce",
        "sourceUrl": "https://github.com/example/ecommerce",
        "tags": ["React", "Node.js", "PostgreSQL", "Stripe"],
        "featured": True
    },
    {
        "title": "Task Management App",
        "description": "Collaborative task management tool with real-time updates.",
        "imageUrl": "https://via.placeholder.com/800x400?text=Task+App",
        "demoUrl": "https://demo.example.com/tasks",
        "sourceUrl": "https://github.com/example/tasks",
        "tags": ["Vue.js", "Firebase", "Tailwind"],
        "featured": True
    },
    {
        "title": "Weather Dashboard",
        "description": "Interactive weather dashboard with forecasts and maps.",
        "imageUrl": "https://via.placeholder.com/800x400?text=Weather",
        "sourceUrl": "https://github.com/example/weather",
        "tags": ["React", "OpenWeather API", "Leaflet"],
        "featured": False
    }
]

def seed_database():
    with app.app_context():
        db.create_all()
        
        # Check if already seeded
        if Project.query.first():
            print("Database already seeded")
            return
        
        for project_data in SAMPLE_PROJECTS:
            project = Project(
                id=f"proj_{uuid.uuid4().hex[:8]}",
                title=project_data["title"],
                description=project_data["description"],
                image_url=project_data.get("imageUrl", ""),
                demo_url=project_data.get("demoUrl"),
                source_url=project_data.get("sourceUrl"),
                tags=project_data.get("tags", []),
                featured=project_data.get("featured", False)
            )
            db.session.add(project)
        
        db.session.commit()
        print(f"Seeded {len(SAMPLE_PROJECTS)} sample projects")

if __name__ == "__main__":
    seed_database()
