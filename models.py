from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()

class Project(db.Model):
    """Project model for portfolio projects with CRUD support"""
    __tablename__ = "projects"
    
    id = db.Column(db.String(50), primary_key=True)  # e.g., "proj_12345"
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=False)
    image_url = db.Column(db.String(500), nullable=True)
    demo_url = db.Column(db.String(500), nullable=True)
    source_url = db.Column(db.String(500), nullable=True)
    tags = db.Column(db.JSON, default=list)  # Technology tags as JSON array
    featured = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def to_dict(self):
        """Convert project to dictionary with camelCase keys"""
        return {
            "projectId": self.id,
            "title": self.title,
            "description": self.description,
            "imageUrl": self.image_url,
            "demoUrl": self.demo_url,
            "sourceUrl": self.source_url,
            "tags": self.tags or [],
            "featured": self.featured,
            "createdAt": self.created_at.isoformat() if self.created_at else None,
            "updatedAt": self.updated_at.isoformat() if self.updated_at else None
        }
    
    def __repr__(self):
        return f"<Project {self.title}>"
