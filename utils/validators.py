import re

EMAIL_REGEX = re.compile(r'^[\w\.-]+@[\w\.-]+\.\w+$')

def validate_contact_form(data):
    errors = {}
    if not data.get('name') or not data.get('name').strip():
        errors['name'] = 'Name is required'
    elif len(data['name']) > 100:
        errors['name'] = 'Name must be at most 100 characters'
    
    if not data.get('email') or not data.get('email').strip():
        errors['email'] = 'Email is required'
    elif not EMAIL_REGEX.match(data['email']):
        errors['email'] = 'Invalid email format'
    
    if data.get('subject') and len(data['subject']) > 200:
        errors['subject'] = 'Subject must be at most 200 characters'
    
    if not data.get('message') or not data.get('message').strip():
        errors['message'] = 'Message is required'
    elif len(data['message']) > 5000:
        errors['message'] = 'Message must be at most 5000 characters'
    
    return (len(errors) == 0, errors)
