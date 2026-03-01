"""
Validation schemas for project CRUD operations
Following Technical Specification patterns
"""

def validate_project_data(data):
    """Validate required fields for project creation"""
    required_fields = ["title", "description"]
    
    for field in required_fields:
        if field not in data:
            return f"Missing required field: {field}"
        if not data[field] or not data[field].strip():
            return f"Field '{field}' cannot be empty"
    
    # Validate title length
    if len(data["title"]) > 200:
        return "Title must be 200 characters or less"
    
    # Validate description length
    if len(data["description"]) > 5000:
        return "Description must be 5000 characters or less"
    
    # Validate tags if provided
    if "tags" in data and data["tags"]:
        if not isinstance(data["tags"], list):
            return "Tags must be an array"
        if len(data["tags"]) > 20:
            return "Maximum 20 tags allowed"
        for tag in data["tags"]:
            if not isinstance(tag, str) or len(tag) > 50:
                return "Each tag must be a string of 50 characters or less"
    
    return None

def validate_project_update(data):
    """Validate fields for project update (all fields optional)"""
    if "title" in data:
        if not data["title"] or not data["title"].strip():
            return "Title cannot be empty"
        if len(data["title"]) > 200:
            return "Title must be 200 characters or less"
    
    if "description" in data:
        if not data["description"] or not data["description"].strip():
            return "Description cannot be empty"
        if len(data["description"]) > 5000:
            return "Description must be 5000 characters or less"
    
    if "tags" in data and data["tags"]:
        if not isinstance(data["tags"], list):
            return "Tags must be an array"
        if len(data["tags"]) > 20:
            return "Maximum 20 tags allowed"
        for tag in data["tags"]:
            if not isinstance(tag, str) or len(tag) > 50:
                return "Each tag must be a string of 50 characters or less"
    
    return None
