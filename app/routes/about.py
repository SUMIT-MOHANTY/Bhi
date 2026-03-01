from flask import Blueprint, request, jsonify
from app.models import db, Biography, Skill, Experience, Education
from datetime import datetime

about_bp = Blueprint('about', __name__, url_prefix='/api/about')

def success_response(data=None, message=""):
    return jsonify({"success": True, "data": data, "message": message})

def error_response(error, status=400):
    return jsonify({"success": False, "error": error}), status

# Biography endpoints
@about_bp.route('/biography', methods=['GET'])
def get_biography():
    bio = Biography.query.first()
    if not bio:
        return error_response("Biography not found", 404)
    return success_response({"id": bio.id, "content": bio.content, "updated_at": bio.updated_at.isoformat()})

@about_bp.route('/biography', methods=['PUT'])
def update_biography():
    data = request.get_json()
    if not data or 'content' not in data:
        return error_response("content is required")
    bio = Biography.query.first()
    if not bio:
        bio = Biography(content=data['content'])
        db.session.add(bio)
    else:
        bio.content = data['content']
        bio.updated_at = datetime.utcnow()
    db.session.commit()
    return success_response({"id": bio.id, "content": bio.content}, "Biography updated")

# Skills endpoints
@about_bp.route('/skills', methods=['GET'])
def get_skills():
    skills = Skill.query.all()
    return success_response([{"id": s.id, "name": s.name, "category": s.category, "proficiency": s.proficiency} for s in skills])

@about_bp.route('/skills', methods=['PUT'])
def update_skills():
    data = request.get_json()
    if not data or 'skills' not in data:
        return error_response("skills list is required")
    Skill.query.delete()
    for s in data['skills']:
        skill = Skill(name=s.get('name'), category=s.get('category', 'general'), proficiency=s.get('proficiency', 5))
        db.session.add(skill)
    db.session.commit()
    return success_response(data['skills'], "Skills updated")

# Experience endpoints
@about_bp.route('/experience', methods=['GET'])
def get_experience():
    exp = Experience.query.order_by(Experience.start_date.desc()).all()
    return success_response([{"id": e.id, "company": e.company, "title": e.title, "start_date": e.start_date, "end_date": e.end_date, "description": e.description, "is_current": e.is_current} for e in exp])

@about_bp.route('/experience', methods=['PUT'])
def update_experience():
    data = request.get_json()
    if not data or 'experience' not in data:
        return error_response("experience list is required")
    Experience.query.delete()
    for e in data['experience']:
        exp = Experience(company=e.get('company'), title=e.get('title'), start_date=e.get('start_date'), end_date=e.get('end_date'), description=e.get('description', ''), is_current=e.get('is_current', False))
        db.session.add(exp)
    db.session.commit()
    return success_response(data['experience'], "Experience updated")

# Education endpoints
@about_bp.route('/education', methods=['GET'])
def get_education():
    edu = Education.query.order_by(Education.start_date.desc()).all()
    return success_response([{"id": e.id, "institution": e.institution, "degree": e.degree, "field": e.field, "start_date": e.start_date, "end_date": e.end_date, "gpa": e.gpa} for e in edu])

@about_bp.route('/education', methods=['PUT'])
def update_education():
    data = request.get_json()
    if not data or 'education' not in data:
        return error_response("education list is required")
    Education.query.delete()
    for e in data['education']:
        edu = Education(institution=e.get('institution'), degree=e.get('degree'), field=e.get('field'), start_date=e.get('start_date'), end_date=e.get('end_date'), gpa=e.get('gpa'))
        db.session.add(edu)
    db.session.commit()
    return success_response(data['education'], "Education updated")

# Combined GET all
@about_bp.route('', methods=['GET'])
def get_about():
    bio = Biography.query.first()
    skills = Skill.query.all()
    exp = Experience.query.order_by(Experience.start_date.desc()).all()
    edu = Education.query.order_by(Education.start_date.desc()).all()
    return success_response({
        "biography": {"id": bio.id, "content": bio.content, "updated_at": bio.updated_at.isoformat()} if bio else None,
        "skills": [{"id": s.id, "name": s.name, "category": s.category, "proficiency": s.proficiency} for s in skills],
        "experience": [{"id": e.id, "company": e.company, "title": e.title, "start_date": e.start_date, "end_date": e.end_date, "description": e.description, "is_current": e.is_current} for e in exp],
        "education": [{"id": e.id, "institution": e.institution, "degree": e.degree, "field": e.field, "start_date": e.start_date, "end_date": e.end_date, "gpa": e.gpa} for e in edu]
    })

@about_bp.route('', methods=['PUT'])
def update_about():
    data = request.get_json()
    if 'biography' in data:
        bio = Biography.query.first()
        if not bio:
            bio = Biography(content=data['biography'].get('content', ''))
            db.session.add(bio)
        else:
            bio.content = data['biography'].get('content', bio.content)
            bio.updated_at = datetime.utcnow()
    if 'skills' in data:
        Skill.query.delete()
        for s in data['skills']:
            db.session.add(Skill(name=s.get('name'), category=s.get('category', 'general'), proficiency=s.get('proficiency', 5)))
    if 'experience' in data:
        Experience.query.delete()
        for e in data['experience']:
            db.session.add(Experience(company=e.get('company'), title=e.get('title'), start_date=e.get('start_date'), end_date=e.get('end_date'), description=e.get('description', ''), is_current=e.get('is_current', False)))
    if 'education' in data:
        Education.query.delete()
        for e in data['education']:
            db.session.add(Education(institution=e.get('institution'), degree=e.get('degree'), field=e.get('field'), start_date=e.get('start_date'), end_date=e.get('end_date'), gpa=e.get('gpa')))
    db.session.commit()
    return success_response(message="About section updated")
