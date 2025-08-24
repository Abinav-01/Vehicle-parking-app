from flask import Blueprint, request, jsonify, session, current_app
from werkzeug.security import check_password_hash
from model import db, User, create_admin, Admin, ParkingLot, ParkingSpot, Reservation
from functools import wraps
import jwt
import math
from datetime import datetime, timedelta
from cache_utils import cache_get, cache_set, cache_delete, CACHE_KEYS, CACHE_TIMEOUTS
from flask import current_app
import math

auth_bp = Blueprint('auth', __name__)

# ==========================
# JWT Utility Functions
# ==========================

def generate_jwt(user, role='user'):
    payload = {
        'user_id': user.id,
        'email': user.email,
        'role': role,
        'exp': datetime.utcnow() + timedelta(hours=12)
    }
    return jwt.encode(payload, current_app.config['SECRET_KEY'], algorithm='HS256')

def decode_jwt(token):
    try:
        payload = jwt.decode(token, current_app.config['SECRET_KEY'], algorithms=['HS256'])
        return payload
    except jwt.ExpiredSignatureError:
        return None
    except jwt.InvalidTokenError:
        return None

# ==========================
# JWT-based Authentication Decorator
# ==========================

def jwt_required(role=None):
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            auth_header = request.headers.get('Authorization')
            if not auth_header or not auth_header.startswith('Bearer '):
                return jsonify({'message': 'Missing or invalid token'}), 401
            token = auth_header.split(' ')[1]
            payload = decode_jwt(token)
            if not payload:
                return jsonify({'message': 'Invalid or expired token'}), 401
            if role and payload.get('role') != role:
                return jsonify({'message': f'{role.capitalize()} access required'}), 403
            request.user = payload
            return f(*args, **kwargs)
        return decorated_function
    return decorator

# ==========================
# Register
# ==========================

@auth_bp.route('/register', methods=['POST'])
def register():
    data = request.get_json()
    if not data or not data.get('username') or not data.get('password') or not data.get('email'):
        return jsonify({'message': 'Missing fields'}), 400
    if User.query.filter_by(username=data['username']).first():
        return jsonify({'message': 'Username already exists'}), 409
    if User.query.filter_by(email=data['email']).first():
        return jsonify({'message': 'Email already exists'}), 409
    user = User(username=data['username'], email=data['email'])
    user.set_password(data['password'])
    # Save address and pincode if provided
    if 'address' in data:
        user.address = data['address']
    if 'pincode' in data:
        user.pincode = data['pincode']
    db.session.add(user)
    db.session.commit()
    return jsonify({'message': 'User registered successfully'}), 201

# ==========================
# Login
# ==========================

@auth_bp.route('/session_login', methods=['POST'])
def session_login():
    data = request.get_json()
    if not data or not data.get('email') or not data.get('password'):
        return jsonify({'message': 'Missing fields'}), 400
    user = User.query.filter_by(email=data['email']).first()
    if not user or not user.check_password(data['password']):
        return jsonify({'message': 'Invalid credentials'}), 401
    token = generate_jwt(user, role='user')
    return jsonify({'message': 'Logged in', 'role': 'user', 'token': token})

# ==========================
# Admin Login
# ==========================
@auth_bp.route('/admin_login', methods=['POST'])
def admin_login():
    data = request.get_json()
    if not data or not data.get('email') or not data.get('password'):
        return jsonify({'message': 'Missing fields'}), 400
    admin = Admin.query.filter_by(email=data['email']).first()
    if not admin or not admin.check_password(data['password']):
        return jsonify({'message': 'Invalid credentials'}), 401
    token = generate_jwt(admin, role='admin')
    return jsonify({'message': 'Logged in', 'role': 'admin', 'token': token})

# ==========================
# Public: Get all parking lots (for users)
# ==========================
@auth_bp.route('/lots', methods=['GET'])
def get_all_lots():
    # Try to get from cache first
    cached_result = cache_get(CACHE_KEYS['PARKING_LOTS_ALL'])
    
    if cached_result is not None:
        return jsonify(cached_result)
    
    # If not in cache, fetch from database
    lots = ParkingLot.query.all()
    result = []
    for lot in lots:
        available = sum(1 for spot in lot.spots if spot.status == 'A')
        result.append({
            'id': lot.id,
            'name': lot.name,
            'address': lot.address,
            'pincode': lot.pincode,
            'price_per_hour': lot.price_per_hour,
            'number_of_spots': lot.number_of_spots,
            'available': available
        })
    
    # Cache the result
    cache_set(CACHE_KEYS['PARKING_LOTS_ALL'], result, timeout=CACHE_TIMEOUTS['PARKING_LOTS'])
    return jsonify(result)

# ==========================
# Get first available spot for a lot (user)
# ==========================
@auth_bp.route('/lots/<int:lot_id>/available_spot', methods=['GET'])
@jwt_required(role='user')
def get_first_available_spot(lot_id):
    from model import ParkingLot, ParkingSpot
    lot = ParkingLot.query.get_or_404(lot_id)
    spot = next((s for s in lot.spots if s.status == 'A'), None)
    if not spot:
        return jsonify({'message': 'No available spot'}), 404
    return jsonify({
        'id': spot.id,
        'spot_number': spot.spot_number,
        'status': spot.status
    })

# ==========================
# User: Reserve a parking spot
# ==========================
@auth_bp.route('/reserve', methods=['POST'])
@jwt_required(role='user')
def reserve_spot():
    data = request.get_json()
    user_id = data.get('user_id')
    lot_id = data.get('lot_id')
    spot_id = data.get('spot_id')
    vehicle_number = data.get('vehicle_number')
    if not all([user_id, lot_id, spot_id, vehicle_number]):
        return jsonify({'message': 'Missing fields'}), 400
    spot = ParkingSpot.query.get(spot_id)
    if not spot or spot.lot_id != int(lot_id):
        return jsonify({'message': 'Invalid spot or lot'}), 400
    if spot.status != 'A':
        return jsonify({'message': 'Spot is not available'}), 400
    # Mark spot as occupied
    spot.status = 'O'
    # Create reservation
    reservation = Reservation(
        spot_id=spot_id,
        user_id=user_id,
        parking_time=datetime.utcnow(),
        remarks=vehicle_number
    )
    db.session.add(reservation)
    db.session.commit()
    
    # Invalidate user reservations cache and parking lots cache
    cache_delete(CACHE_KEYS['USER_RESERVATIONS'].format(user_id=user_id))
    cache_delete(CACHE_KEYS['PARKING_LOTS_ALL'])
    
    return jsonify({'message': 'Spot reserved successfully', 'reservation_id': reservation.id})

# ==========================
# Get all reservations for the logged-in user
# ==========================
@auth_bp.route('/user/reservations', methods=['GET'])
@jwt_required(role='user')
def get_user_reservations():
    user_id = request.user['user_id']
    
    # Try to get from cache first
    cache_key = CACHE_KEYS['USER_RESERVATIONS'].format(user_id=user_id)
    cached_result = cache_get(cache_key)
    
    if cached_result is not None:
        return jsonify(cached_result)
    
    # If not in cache, fetch from database
    reservations = Reservation.query.filter_by(user_id=user_id).order_by(Reservation.parking_time.desc()).all()
    result = []
    for r in reservations:
        lot = ParkingLot.query.get(r.spot.lot_id) if r.spot else None
        result.append({
            'id': r.id,
            'spot_id': r.spot_id,
            'lot_id': r.spot.lot_id if r.spot else None,
            'lot_name': lot.name if lot else '',
            'lot_address': lot.address if lot else '',
            'vehicle_number': r.remarks,
            'parking_time': r.parking_time,
            'leaving_time': r.leaving_time,
            'cost': r.cost,
            'active': r.leaving_time is None,
            'price_per_hour': lot.price_per_hour if lot else 0
        })
    
    # Cache the result
    cache_set(cache_key, result, timeout=CACHE_TIMEOUTS['USER_RESERVATIONS'])
    return jsonify(result)

# ==========================
# Release a reservation (user leaves a spot)
# ==========================
@auth_bp.route('/user/release', methods=['POST'])
@jwt_required(role='user')
def release_reservation():
    data = request.get_json()
    reservation_id = data.get('reservation_id')
    if not reservation_id:
        return jsonify({'message': 'Missing reservation_id'}), 400
    reservation = Reservation.query.get(reservation_id)
    if not reservation or reservation.leaving_time is not None:
        return jsonify({'message': 'Invalid or already released reservation'}), 400
    if reservation.user_id != request.user['user_id']:
        return jsonify({'message': 'Unauthorized'}), 403
    # Set leaving_time and calculate cost
    reservation.leaving_time = datetime.utcnow()
    lot = ParkingLot.query.get(reservation.spot.lot_id)
    duration = (reservation.leaving_time - reservation.parking_time).total_seconds() / 3600.0
    hours = math.ceil(duration)
    reservation.cost = round((lot.price_per_hour if lot else 0) * max(hours, 1), 2)  # min 1 hour charge
    # Mark spot as available
    reservation.spot.status = 'A'
    db.session.commit()
    
    # Invalidate user reservations cache and parking lots cache
    cache_delete(CACHE_KEYS['USER_RESERVATIONS'].format(user_id=reservation.user_id))
    cache_delete(CACHE_KEYS['PARKING_LOTS_ALL'])
    
    return jsonify({
        'message': 'Spot released',
        'reservation_id': reservation.id,
        'leaving_time': reservation.leaving_time,
        'cost': reservation.cost
    })

# ==========================
# Get and update user profile
# ==========================
@auth_bp.route('/user/profile', methods=['GET'])
@jwt_required(role='user')
def get_user_profile():
    user_id = request.user['user_id']
    user = User.query.get(user_id)
    if not user:
        return jsonify({'message': 'User not found'}), 404
    return jsonify({
        'email': user.email,
        'username': user.username,
        'address': user.address,
        'pincode': user.pincode
    })

@auth_bp.route('/user/profile', methods=['PUT'])
@jwt_required(role='user')
def update_user_profile():
    user_id = request.user['user_id']
    user = User.query.get(user_id)
    if not user:
        return jsonify({'message': 'User not found'}), 404
    data = request.get_json()
    if 'email' in data:
        user.email = data['email']
    if 'username' in data:
        user.username = data['username']
    if 'address' in data:
        user.address = data['address']
    if 'pincode' in data:
        user.pincode = data['pincode']
    db.session.commit()
    
    # Invalidate user reservations cache since user data changed
    cache_delete(CACHE_KEYS['USER_RESERVATIONS'].format(user_id=user_id))
    
    return jsonify({'message': 'Profile updated successfully'})

# ==========================
# Example Protected Route (JWT)
# ==========================

@auth_bp.route('/protected', methods=['GET'])
@jwt_required(role='user')
def protected():
    return jsonify({'message': 'You are a user and your token is valid!', 'user': request.user})
