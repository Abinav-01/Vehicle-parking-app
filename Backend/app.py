from flask import Flask
from flask_cors import CORS
from flask_caching import Cache
from model import db, create_admin
from routes.auth import auth_bp
from routes.admin import admin_bp
from routes.user import user_bp
from celery_config import create_celery
import os
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your_secret_key'  # Change this for production
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///parking.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Celery configuration
app.config['CELERY_BROKER_URL'] = os.getenv('CELERY_BROKER_URL', 'redis://localhost:6379/0')
app.config['CELERY_RESULT_BACKEND'] = os.getenv('CELERY_RESULT_BACKEND', 'redis://localhost:6379/0')

# Cache configuration
app.config['CACHE_TYPE'] = 'redis'
app.config['CACHE_REDIS_URL'] = os.getenv('CACHE_REDIS_URL', 'redis://localhost:6379/1')
app.config['CACHE_DEFAULT_TIMEOUT'] = 300  # 5 minutes default
app.config['CACHE_KEY_PREFIX'] = 'parking_app_'

# Email configuration
app.config['MAIL_SERVER'] = os.getenv('MAIL_SERVER', 'smtp.gmail.com')
app.config['MAIL_PORT'] = int(os.getenv('MAIL_PORT', 587))
app.config['MAIL_USE_TLS'] = True
app.config['MAIL_USERNAME'] = os.getenv('MAIL_USERNAME', 'your-email@gmail.com')
app.config['MAIL_PASSWORD'] = os.getenv('MAIL_PASSWORD', 'your-app-password')

db.init_app(app)
CORS(app)

# Initialize cache
cache = Cache(app)

# Register blueprints
app.register_blueprint(auth_bp)
app.register_blueprint(admin_bp, url_prefix='/admin')
app.register_blueprint(user_bp, url_prefix='/user')

# Initialize Celery
celery = create_celery(app)

with app.app_context():
    db.create_all()
    create_admin()

@app.route('/')
def index():
    return "Vehicle Parking App API is running."

if __name__ == '__main__':
    app.run(debug=True)
