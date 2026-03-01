from flask import Flask, jsonify, request
from flask_cors import CORS
from models import db, Project
from schemas import validate_project_data, validate_project_update
import os

app = Flask(__name__)
CORS(app)

# Database configuration
basedir = os.path.abspath(os.path.dirname(__file__))
app.config["SQLALCHEMY_DATABASE_URI"] = f"sqlite:///{os.path.join(basedir, 'portfolio.db')}"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.config["JSON_SORT_KEYS"] = False

db.init_app(app)

# Risk Mitigation: Rate limiting decorator
def rate_limit(max_requests=100, window=60):
    """Simple rate limiting decorator for API protection"""
    from functools import wraps
    import time
    requests_log = {}
    
    def decorator(f):
        @wraps(f)
        def decorated(*args, **kwargs):
            client_ip = request.remote_addr
            current_time = time.time()
            
            if client_ip not in requests_log:
                requests_log[client_ip] = []
            
            # Remove old requests outside window
            requests_log[client_ip] = [t for t in requests_log[client_ip] if current_time - t < window]
            
            if len(requests_log[client_ip]) >= max_requests:
                return jsonify({"error": "Rate limit exceeded", "code": "RATE_LIMIT_EXCEEDED"}), 429
            
            requests_log[client_ip].append(current_time)
            return f(*args, **kwargs)
        return decorated
    return decorator

@app.route("/api/v1/projects", methods=["GET"])
@rate_limit(max_requests=60, window=60)
def get_all_projects():
    """GET all projects - Returns list of all portfolio projects"""
    try:
        page = request.args.get("page", 1, type=int)
        per_page = request.args.get("per_page", 10, type=int)
        per_page = min(per_page, 50)  # Limit max results
        
        pagination = Project.query.order_by(Project.created_at.desc()).paginate(
            page=page, per_page=per_page, error_out=False
        )
        
        projects = [p.to_dict() for p in pagination.items]
        
        return jsonify({
            "projects": projects,
            "total": pagination.total,
            "page": page,
            "per_page": per_page,
            "pages": pagination.pages
        }), 200
    except Exception as e:
        return jsonify({"error": "Failed to fetch projects", "details": str(e)}), 500

@app.route("/api/v1/projects/<project_id>", methods=["GET"])
@rate_limit(max_requests=60, window=60)
def get_single_project(project_id):
    """GET single project - Returns a specific project by ID"""
    try:
        project = Project.query.get(project_id)
        if not project:
            return jsonify({"error": "Project not found", "code": "PROJECT_NOT_FOUND"}), 404
        
        return jsonify(project.to_dict()), 200
    except Exception as e:
        return jsonify({"error": "Failed to fetch project", "details": str(e)}), 500

@app.route("/api/v1/projects", methods=["POST"])
@rate_limit(max_requests=20, window=60)
def create_project():
    """POST new project - Create a new portfolio project"""
    try:
        data = request.get_json()
        if not data:
            return jsonify({"error": "Invalid JSON payload", "code": "INVALID_PAYLOAD"}), 400
        
        # Validate required fields
        validation_error = validate_project_data(data)
        if validation_error:
            return jsonify({"error": validation_error, "code": "VALIDATION_ERROR"}), 400
        
        # Sanitize and validate image URL if provided
        image_url = data.get("image_url", "").strip()
        if image_url and not is_valid_url(image_url):
            return jsonify({"error": "Invalid image URL format", "code": "INVALID_IMAGE_URL"}), 400
        
        project = Project(
            title=data["title"].strip(),
            description=data["description"].strip(),
            image_url=image_url,
            demo_url=data.get("demo_url", "").strip() or None,
            source_url=data.get("source_url", "").strip() or None,
            tags=data.get("tags", []),
            featured=data.get("featured", False)
        )
        
        db.session.add(project)
        db.session.commit()
        
        return jsonify(project.to_dict()), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": "Failed to create project", "details": str(e)}), 500

@app.route("/api/v1/projects/<project_id>", methods=["PUT"])
@rate_limit(max_requests=20, window=60)
def update_project(project_id):
    """PUT update project - Update an existing project"""
    try:
        project = Project.query.get(project_id)
        if not project:
            return jsonify({"error": "Project not found", "code": "PROJECT_NOT_FOUND"}), 404
        
        data = request.get_json()
        if not data:
            return jsonify({"error": "Invalid JSON payload", "code": "INVALID_PAYLOAD"}), 400
        
        validation_error = validate_project_update(data)
        if validation_error:
            return jsonify({"error": validation_error, "code": "VALIDATION_ERROR"}), 400
        
        # Update fields if provided
        if "title" in data:
            project.title = data["title"].strip()
        if "description" in data:
            project.description = data["description"].strip()
        if "image_url" in data:
            image_url = data["image_url"].strip()
            if image_url and not is_valid_url(image_url):
                return jsonify({"error": "Invalid image URL format", "code": "INVALID_IMAGE_URL"}), 400
            project.image_url = image_url
        if "demo_url" in data:
            project.demo_url = data["demo_url"].strip() or None
        if "source_url" in data:
            project.source_url = data["source_url"].strip() or None
        if "tags" in data:
            project.tags = data["tags"]
        if "featured" in data:
            project.featured = data["featured"]
        
        db.session.commit()
        
        return jsonify(project.to_dict()), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": "Failed to update project", "details": str(e)}), 500

@app.route("/api/v1/projects/<project_id>", methods=["DELETE"])
@rate_limit(max_requests=20, window=60)
def delete_project(project_id):
    """DELETE project - Delete a project by ID"""
    try:
        project = Project.query.get(project_id)
        if not project:
            return jsonify({"error": "Project not found", "code": "PROJECT_NOT_FOUND"}), 404
        
        db.session.delete(project)
        db.session.commit()
        
        return jsonify({"message": "Project deleted successfully", "project_id": project_id}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": "Failed to delete project", "details": str(e)}), 500

def is_valid_url(url):
    """Validate URL format for security"""
    from urllib.parse import urlparse
    try:
        result = urlparse(url)
        return all([result.scheme, result.netloc]) and result.scheme in ["http", "https"]
    except:
        return False

@app.errorhandler(404)
def not_found(e):
    return jsonify({"error": "Endpoint not found", "code": "NOT_FOUND"}), 404

@app.errorhandler(500)
def server_error(e):
    return jsonify({"error": "Internal server error", "code": "INTERNAL_ERROR"}), 500

if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    app.run(debug=True, host="0.0.0.0", port=5000)
