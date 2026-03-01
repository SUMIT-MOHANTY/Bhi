import os

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY', 'dev-secret-key')
    SQLALCHEMY_DATABASE_URI = 'sqlite:///instance/contact.db'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    EMAIL_API_KEY = os.environ.get('EMAIL_API_KEY', 'placeholder-key')
