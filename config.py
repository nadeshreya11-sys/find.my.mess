import os

class Config:
    # Secret key for CSRF protection and session signing
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-secret-key-12345-change-in-production'
    
    # Database configuration
    BASE_DIR = os.path.abspath(os.path.dirname(__file__))
    SQLALCHEMY_DATABASE_URI = 'sqlite:///' + os.path.join(BASE_DIR, 'findmymess.db')
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # Image upload configuration
    UPLOAD_FOLDER = os.path.join(BASE_DIR, 'static', 'uploads')
    # Allowed image file extensions
    ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif'}
    # Limit max upload size to 5MB
    MAX_CONTENT_LENGTH = 5 * 1024 * 1024
