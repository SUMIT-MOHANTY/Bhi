from flask import Flask
from flask_cors import CORS
from app.models import db
from app.routes.about import about_bp

def create_app():
    app = Flask(__name__)
    app.config.from_object('config.Config')
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///about.db'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    CORS(app)
    db.init_app(app)
    app.register_blueprint(about_bp)
    with app.app_context():
        db.create_all()
    return app
