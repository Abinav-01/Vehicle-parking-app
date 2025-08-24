from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash

db = SQLAlchemy()

# ==============================
# User Model
# ==============================
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(128), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    address = db.Column(db.String(255))
    pincode = db.Column(db.String(10))

    reservations = db.relationship('Reservation', backref='user', lazy=True)

    def __init__(self, username, email, address=None, pincode=None):
        self.username = username
        self.email = email
        self.address = address
        self.pincode = pincode
        self.password_hash = ''  # Will be set by set_password method

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

# ==============================
# Admin Model
# ==============================
class Admin(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(128), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

# ==============================
# Parking Lot Model
# ==============================
class ParkingLot(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    address = db.Column(db.String(255))
    pincode = db.Column(db.String(10))
    price_per_hour = db.Column(db.Float, nullable=False)
    number_of_spots = db.Column(db.Integer, nullable=False)

    spots = db.relationship('ParkingSpot', backref='lot', cascade="all, delete", lazy=True)

# ==============================
# Parking Spot Model
# ==============================
class ParkingSpot(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    lot_id = db.Column(db.Integer, db.ForeignKey('parking_lot.id'), nullable=False)
    spot_number = db.Column(db.String(10), nullable=False)
    status = db.Column(db.String(1), default='A')  # A - Available, O - Occupied

    reservation = db.relationship('Reservation', backref='spot', uselist=False, lazy=True)

# ==============================
# Reservation Model
# ==============================
class Reservation(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    spot_id = db.Column(db.Integer, db.ForeignKey('parking_spot.id'), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    parking_time = db.Column(db.DateTime, default=datetime.utcnow)
    leaving_time = db.Column(db.DateTime, nullable=True)
    cost = db.Column(db.Float, default=0.0)
    remarks = db.Column(db.String(255), nullable=True)

# ==============================
# Admin Creation Logic
# ==============================
def create_admin():
    try:
        admin = Admin.query.filter_by(email='admin@parking.com').first()
        if not admin:
            new_admin = Admin(
                username='admin',
                email='admin@parking.com',
            )
            new_admin.set_password('admin123')  # Default password
            db.session.add(new_admin)
            db.session.commit()
            print("Admin user created successfully")
        else:
            print("Admin user already exists")
    except Exception as e:
        print(f"Error creating admin user: {e}")
        db.session.rollback()
