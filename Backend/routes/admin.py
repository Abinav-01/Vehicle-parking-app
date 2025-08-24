from flask import Blueprint, request, jsonify, current_app
from model import db, ParkingLot, ParkingSpot, Reservation, User
from routes.auth import jwt_required
from cache_utils import cache_delete, CACHE_KEYS, invalidate_all_cache, get_cache

admin_bp = Blueprint('admin', __name__)

def invalidate_parking_lots_cache():
    """Invalidate parking lots cache when data changes"""
    cache_delete(CACHE_KEYS['PARKING_LOTS_ALL'])

# Create Parking Lot (auto-generate spots)
@admin_bp.route('/lots', methods=['POST'])
@jwt_required(role='admin')
def create_lot():
    data = request.get_json()
    name = data.get('name')
    address = data.get('address')
    pincode = data.get('pincode')
    price_per_hour = data.get('price_per_hour')
    number_of_spots = data.get('number_of_spots')
    if not all([name, price_per_hour, number_of_spots]):
        return jsonify({'message': 'Missing required fields'}), 400
    lot = ParkingLot(name=name, address=address, pincode=pincode, price_per_hour=price_per_hour, number_of_spots=number_of_spots)
    db.session.add(lot)
    db.session.commit()
    # Create spots
    for i in range(1, number_of_spots+1):
        spot = ParkingSpot(lot_id=lot.id, spot_number=str(i))
        db.session.add(spot)
    db.session.commit()
    
    # Invalidate cache after creating new lot
    invalidate_parking_lots_cache()
    
    return jsonify({'message': 'Parking lot created', 'lot_id': lot.id}), 201

# Get all parking lots
@admin_bp.route('/lots', methods=['GET'])
@jwt_required(role='admin')
def get_lots():
    lots = ParkingLot.query.all()
    result = []
    for lot in lots:
        result.append({
            'id': lot.id,
            'name': lot.name,
            'address': lot.address,
            'pincode': lot.pincode,
            'price_per_hour': lot.price_per_hour,
            'number_of_spots': lot.number_of_spots
        })
    return jsonify(result)

# Edit parking lot
@admin_bp.route('/lots/<int:lot_id>', methods=['PUT'])
@jwt_required(role='admin')
def edit_lot(lot_id):
    lot = ParkingLot.query.get_or_404(lot_id)
    data = request.get_json()
    lot.name = data.get('name', lot.name)
    lot.address = data.get('address', lot.address)
    lot.pincode = data.get('pincode', lot.pincode)
    lot.price_per_hour = data.get('price_per_hour', lot.price_per_hour)
    new_num_spots = data.get('number_of_spots', lot.number_of_spots)
    try:
        new_num_spots = int(new_num_spots)
    except (TypeError, ValueError):
        new_num_spots = lot.number_of_spots
    current_num_spots = lot.number_of_spots
    if new_num_spots < current_num_spots:
        # Only decrease if enough available spots
        available_spots = [s for s in lot.spots if s.status == 'A']
        num_to_remove = current_num_spots - new_num_spots
        if len(available_spots) < num_to_remove:
            return jsonify({'message': f'Cannot decrease: only {len(available_spots)} spots are available to remove.'}), 400
        # Remove extra available spots (highest spot_number first)
        spots_to_remove = sorted(available_spots, key=lambda s: int(s.spot_number), reverse=True)[:num_to_remove]
        for spot in spots_to_remove:
            db.session.delete(spot)
        lot.number_of_spots = new_num_spots
    elif new_num_spots > current_num_spots:
        # Add new spots
        for i in range(current_num_spots + 1, new_num_spots + 1):
            spot = ParkingSpot(lot_id=lot.id, spot_number=str(i))
            db.session.add(spot)
        lot.number_of_spots = new_num_spots
    # else: no change
    db.session.commit()
    
    # Invalidate cache after updating lot
    invalidate_parking_lots_cache()
    
    return jsonify({'message': 'Parking lot updated'})

# Delete parking lot (only if all spots are empty)
@admin_bp.route('/lots/<int:lot_id>', methods=['DELETE'])
@jwt_required(role='admin')
def delete_lot(lot_id):
    lot = ParkingLot.query.get_or_404(lot_id)
    for spot in lot.spots:
        if spot.status != 'A':
            return jsonify({'message': 'Cannot delete lot: not all spots are empty'}), 400
    db.session.delete(lot)
    db.session.commit()
    
    # Invalidate cache after deleting lot
    invalidate_parking_lots_cache()
    
    return jsonify({'message': 'Parking lot deleted'})

# ==========================
# Cache Management Endpoints
# ==========================
@admin_bp.route('/cache/clear', methods=['POST'])
@jwt_required(role='admin')
def clear_all_cache():
    """Clear all cache entries (admin only)"""
    try:
        success = invalidate_all_cache()
        if success:
            return jsonify({'message': 'All cache entries cleared successfully'})
        else:
            return jsonify({'message': 'Failed to clear cache'}), 500
    except Exception as e:
        return jsonify({'message': f'Error clearing cache: {str(e)}'}), 500

@admin_bp.route('/cache/status', methods=['GET'])
@jwt_required(role='admin')
def get_cache_status():
    """Get cache status and statistics (admin only)"""
    try:
        cache = get_cache()
        if cache:
            # Get cache info (this might vary depending on cache backend)
            cache_info = {
                'cache_type': 'redis',
                'status': 'active',
                'message': 'Cache is operational'
            }
            return jsonify(cache_info)
        else:
            return jsonify({'message': 'Cache not available'}), 500
    except Exception as e:
        return jsonify({'message': f'Error getting cache status: {str(e)}'}), 500

# Get all spots for a parking lot
@admin_bp.route('/lots/<int:lot_id>/spots', methods=['GET'])
@jwt_required(role='admin')
def get_lot_spots(lot_id):
    lot = ParkingLot.query.get_or_404(lot_id)
    spots = [
        {
            'id': spot.id,
            'spot_number': spot.spot_number,
            'status': spot.status
        } for spot in lot.spots
    ]
    return jsonify(spots)

# Get details for a parking spot (with reservation and user info if occupied)
@admin_bp.route('/spots/<int:spot_id>', methods=['GET'])
@jwt_required(role='admin')
def get_spot_details(spot_id):
    spot = ParkingSpot.query.get_or_404(spot_id)
    spot_info = {
        'id': spot.id,
        'spot_number': spot.spot_number,
        'status': spot.status
    }
    if spot.status != 'A' and spot.reservation:
        res = spot.reservation
        user = res.user
        spot_info['reservation'] = {
            'customer_id': user.id,
            'customer_name': user.username,
            'customer_email': user.email,
            'vehicle_number': res.remarks,  # Assuming vehicle number is stored in remarks
            'parking_time': res.parking_time,
            'leaving_time': res.leaving_time,
            'cost': res.cost
        }
    return jsonify(spot_info)

# Delete a parking spot (only if available)
@admin_bp.route('/spots/<int:spot_id>', methods=['DELETE'])
@jwt_required(role='admin')
def delete_spot(spot_id):
    spot = ParkingSpot.query.get_or_404(spot_id)
    if spot.status != 'A':
        return jsonify({'message': 'Cannot delete an occupied spot'}), 400
    db.session.delete(spot)
    db.session.commit()
    return jsonify({'message': 'Spot deleted'})

# Get all users (for admin)
@admin_bp.route('/users', methods=['GET'])
@jwt_required(role='admin')
def get_users():
    users = User.query.all()
    result = []
    for user in users:
        result.append({
            'id': user.id,
            'email': user.email,
            'username': user.username,
            'address': getattr(user, 'address', ''),
            'pincode': getattr(user, 'pincode', '')
        })
    return jsonify(result)

@admin_bp.route('/lots/revenue', methods=['GET'])
@jwt_required(role='admin')
def get_lots_revenue():
    lots = ParkingLot.query.all()
    result = []
    for lot in lots:
        revenue = 0.0
        # Sum all reservations for this lot
        reservations = Reservation.query.join(ParkingSpot).filter(ParkingSpot.lot_id == lot.id).all()
        for reservation in reservations:
            if hasattr(reservation, 'cost') and reservation.cost:
                revenue += reservation.cost
        result.append({
            'lot_id': lot.id,
            'lot_name': lot.name,
            'revenue': revenue
        })
    return jsonify(result)
