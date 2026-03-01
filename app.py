from flask import Flask
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from models import db
from config import Config
from routes.contact import contact_bp
import logging

logging.basicConfig(level=logging.INFO)

limiter = Limiter(key_func=get_remote_address, default_limits=[])

def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)
    
    db.init_app(app)
    limiter.init_app(app)
    
    app.register_blueprint(contact_bp)
    
    with app.app_context():
        db.create_all()
    
    return app

app = create_app()

if __name__ == '__main__':
    app.run(debug=True)
