from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash

# Initialize the SQLAlchemy object
db = SQLAlchemy()

class User(db.Model, UserMixin):
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    phone = db.Column(db.String(20), nullable=True)
    gender = db.Column(db.String(10), default='male', nullable=False) # 'male', 'female'
    role = db.Column(db.String(20), default='user', nullable=False) # 'user', 'owner', 'admin'
    is_active = db.Column(db.Boolean, default=True, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    
    # Relationships
    messes = db.relationship('Mess', backref='owner', lazy=True, cascade="all, delete-orphan")
    reviews = db.relationship('Review', backref='author', lazy=True, cascade="all, delete-orphan")
    bookings = db.relationship('Booking', backref='user', lazy=True, cascade="all, delete-orphan")
    
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
        
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def __repr__(self):
        return f"<User {self.email} ({self.role})>"


class Mess(db.Model):
    __tablename__ = 'messes'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text, nullable=False)
    address = db.Column(db.String(255), nullable=False)
    location = db.Column(db.String(100), nullable=False)
    
    # Separated charges
    price_boys = db.Column(db.Float, nullable=False, default=0.0)      # Monthly for boys
    price_girls = db.Column(db.Float, nullable=False, default=0.0)     # Monthly for girls
    price_per_plate = db.Column(db.Float, nullable=False, default=0.0) # Single meal charge
    
    # Delivery configuration
    has_delivery = db.Column(db.Boolean, default=False, nullable=False)
    delivery_charge = db.Column(db.Float, default=0.0, nullable=False)
    
    contact = db.Column(db.String(20), nullable=False)
    menu = db.Column(db.Text, nullable=False)
    image = db.Column(db.String(255), default='default_mess.jpg', nullable=False)
    status = db.Column(db.String(20), default='pending', nullable=False)
    owner_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    
    # Relationships
    reviews = db.relationship('Review', backref='mess', lazy=True, cascade="all, delete-orphan")
    bookings = db.relationship('Booking', backref='mess', lazy=True, cascade="all, delete-orphan")
    
    @property
    def average_rating(self):
        if not self.reviews:
            return 0.0
        return round(sum(review.rating for review in self.reviews) / len(self.reviews), 1)

    def __repr__(self):
        return f"<Mess {self.name} ({self.status})>"


class Review(db.Model):
    __tablename__ = 'reviews'
    
    id = db.Column(db.Integer, primary_key=True)
    rating = db.Column(db.Integer, nullable=False)
    comment = db.Column(db.Text, nullable=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), nullable=False)
    mess_id = db.Column(db.Integer, db.ForeignKey('messes.id', ondelete='CASCADE'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)

    def __repr__(self):
        return f"<Review {self.rating} stars for Mess {self.mess_id} by User {self.user_id}>"


class Booking(db.Model):
    __tablename__ = 'bookings'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), nullable=False)
    mess_id = db.Column(db.Integer, db.ForeignKey('messes.id', ondelete='CASCADE'), nullable=False)
    booking_type = db.Column(db.String(20), nullable=False) # 'monthly' or 'daily'
    amount_paid = db.Column(db.Float, nullable=False)
    has_delivery = db.Column(db.Boolean, default=False, nullable=False)
    start_date = db.Column(db.DateTime, nullable=False)
    end_date = db.Column(db.DateTime, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)

    def __repr__(self):
        return f"<Booking {self.booking_type} for Mess {self.mess_id} by User {self.user_id}>"
