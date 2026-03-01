from flask import Blueprint, request, jsonify
from models import db, ContactSubmission
from utils.validators import validate_contact_form
from services.email_service import send_contact_notification

contact_bp = Blueprint('contact', __name__, url_prefix='/api')

@contact_bp.route('/contact', methods=['POST'])
def submit_contact():
    try:
        data = request.get_json()
        if not data:
            return jsonify(success=False, message='Invalid JSON'), 400
        
        is_valid, errors = validate_contact_form(data)
        if not is_valid:
            return jsonify(success=False, errors=errors), 400
        
        submission = ContactSubmission(
            name=data['name'].strip(),
            email=data['email'].strip(),
            subject=data.get('subject', '').strip() or None,
            message=data['message'].strip()
        )
        db.session.add(submission)
        db.session.commit()
        
        send_contact_notification(submission)
        
        return jsonify(
            success=True,
            message='Submission received',
            id=submission.id
        ), 201
    except Exception as e:
        db.session.rollback()
        return jsonify(success=False, message='Internal server error'), 500
