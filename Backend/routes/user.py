from flask import Blueprint, request, jsonify
from model import db, User, Reservation, ParkingLot, ParkingSpot
from routes.auth import jwt_required
from datetime import datetime, timedelta
from sqlalchemy import and_

user_bp = Blueprint('user', __name__)

# ==========================
# User Dashboard Statistics
# ==========================
@user_bp.route('/dashboard/stats', methods=['GET'])
@jwt_required(role='user')
def get_user_dashboard_stats():
    """Get user dashboard statistics"""
    user_id = request.user['user_id']
    
    try:
        # Get total reservations
        total_reservations = Reservation.query.filter_by(user_id=user_id).count()
        
        # Get active reservations
        active_reservations = Reservation.query.filter(
            and_(
                Reservation.user_id == user_id,
                Reservation.leaving_time.is_(None)
            )
        ).count()
        
        # Get total spent
        total_spent = db.session.query(db.func.sum(Reservation.cost)).filter(
            and_(
                Reservation.user_id == user_id,
                Reservation.cost.isnot(None)
            )
        ).scalar() or 0
        
        # Get most used parking lot
        lot_usage = db.session.query(
            ParkingLot.name,
            db.func.count(Reservation.id).label('count')
        ).join(ParkingSpot).join(Reservation).filter(
            Reservation.user_id == user_id
        ).group_by(ParkingLot.id).order_by(db.func.count(Reservation.id).desc()).first()
        
        most_used_lot = lot_usage.name if lot_usage else 'None'
        
        # Get this month's statistics
        now = datetime.utcnow()
        month_start = datetime(now.year, now.month, 1)
        month_reservations = Reservation.query.filter(
            and_(
                Reservation.user_id == user_id,
                Reservation.parking_time >= month_start
            )
        ).count()
        
        month_spent = db.session.query(db.func.sum(Reservation.cost)).filter(
            and_(
                Reservation.user_id == user_id,
                Reservation.cost.isnot(None),
                Reservation.parking_time >= month_start
            )
        ).scalar() or 0
        
        return jsonify({
            'total_reservations': total_reservations,
            'active_reservations': active_reservations,
            'total_spent': float(total_spent),
            'most_used_lot': most_used_lot,
            'month_reservations': month_reservations,
            'month_spent': float(month_spent)
        })
        
    except Exception as e:
        return jsonify({'message': f'Error getting dashboard stats: {str(e)}'}), 500

# ==========================
# Export User Data as CSV
# ==========================
@user_bp.route('/export/csv', methods=['GET'])
@jwt_required(role='user')
def export_user_csv_download():
    """Export user's parking history as CSV and return for download"""
    user_id = request.user['user_id']
    
    try:
        from flask import send_file
        import io
        import csv
        from datetime import datetime
        
        user = User.query.get(user_id)
        if not user:
            return jsonify({'message': 'User not found'}), 404
        
        # Get all reservations for the user
        reservations = Reservation.query.filter_by(user_id=user_id).order_by(Reservation.parking_time.desc()).all()
        
        # Create CSV content
        output = io.StringIO()
        writer = csv.writer(output)
        
        # Write header with comprehensive details
        writer.writerow([
            'Reservation ID', 
            'Spot ID', 
            'Lot ID',
            'Lot Name', 
            'Spot Number', 
            'Parking Time', 
            'Leaving Time', 
            'Duration (hours)', 
            'Cost ($)', 
            'Vehicle Number', 
            'Status',
            'Created Date'
        ])
        
        # Write data
        for reservation in reservations:
            lot = ParkingLot.query.get(reservation.spot.lot_id) if reservation.spot else None
            duration = 0
            if reservation.leaving_time and reservation.parking_time:
                duration = (reservation.leaving_time - reservation.parking_time).total_seconds() / 3600
            
            # Determine status
            status = 'Active' if reservation.leaving_time is None else 'Completed'
            
            writer.writerow([
                reservation.id,
                reservation.spot_id,
                lot.id if lot else 'N/A',
                lot.name if lot else 'N/A',
                reservation.spot.spot_number if reservation.spot else 'N/A',
                reservation.parking_time.strftime('%Y-%m-%d %H:%M:%S') if reservation.parking_time else 'N/A',
                reservation.leaving_time.strftime('%Y-%m-%d %H:%M:%S') if reservation.leaving_time else 'N/A',
                round(duration, 2),
                reservation.cost or 0,
                reservation.remarks or 'N/A',
                status,
                reservation.parking_time.strftime('%Y-%m-%d') if reservation.parking_time else 'N/A'
            ])
        
        # Prepare file for download
        output.seek(0)
        csv_content = output.getvalue()
        output.close()
        
        # Create file-like object for download
        csv_file = io.BytesIO(csv_content.encode('utf-8'))
        csv_file.seek(0)
        
        # Generate filename with timestamp
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f'parking_history_{user.username}_{timestamp}.csv'
        
        return send_file(
            csv_file,
            mimetype='text/csv',
            as_attachment=True,
            download_name=filename
        )
        
    except Exception as e:
        return jsonify({'message': f'Error exporting CSV: {str(e)}'}), 500



# ==========================
# Get User's Parking History
# ==========================
@user_bp.route('/history', methods=['GET'])
@jwt_required(role='user')
def get_user_history():
    """Get user's parking history with pagination"""
    user_id = request.user['user_id']
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 10, type=int)
    
    try:
        reservations = Reservation.query.filter_by(user_id=user_id)\
            .order_by(Reservation.parking_time.desc())\
            .paginate(page=page, per_page=per_page, error_out=False)
        
        result = []
        for reservation in reservations.items:
            lot = ParkingLot.query.get(reservation.spot.lot_id) if reservation.spot else None
            duration = 0
            if reservation.leaving_time and reservation.parking_time:
                duration = (reservation.leaving_time - reservation.parking_time).total_seconds() / 3600
            
            result.append({
                'id': reservation.id,
                'spot_id': reservation.spot_id,
                'lot_name': lot.name if lot else 'N/A',
                'spot_number': reservation.spot.spot_number if reservation.spot else 'N/A',
                'parking_time': reservation.parking_time.isoformat() if reservation.parking_time else None,
                'leaving_time': reservation.leaving_time.isoformat() if reservation.leaving_time else None,
                'duration_hours': round(duration, 2),
                'cost': reservation.cost or 0,
                'vehicle_number': reservation.remarks or 'N/A',
                'status': 'active' if reservation.leaving_time is None else 'completed'
            })
        
        return jsonify({
            'reservations': result,
            'pagination': {
                'page': page,
                'per_page': per_page,
                'total': reservations.total,
                'pages': reservations.pages,
                'has_next': reservations.has_next,
                'has_prev': reservations.has_prev
            }
        })
        
    except Exception as e:
        return jsonify({'message': f'Error getting parking history: {str(e)}'}), 500

# ==========================
# Get User's Favorite Parking Lots
# ==========================
@user_bp.route('/favorites', methods=['GET'])
@jwt_required(role='user')
def get_user_favorites():
    """Get user's most used parking lots"""
    user_id = request.user['user_id']
    
    try:
        # Get parking lots ordered by usage
        lot_usage = db.session.query(
            ParkingLot.id,
            ParkingLot.name,
            ParkingLot.address,
            ParkingLot.price_per_hour,
            db.func.count(Reservation.id).label('usage_count'),
            db.func.sum(Reservation.cost).label('total_spent')
        ).join(ParkingSpot).join(Reservation).filter(
            Reservation.user_id == user_id
        ).group_by(ParkingLot.id).order_by(db.func.count(Reservation.id).desc()).limit(5).all()
        
        result = []
        for lot in lot_usage:
            result.append({
                'id': lot.id,
                'name': lot.name,
                'address': lot.address,
                'price_per_hour': lot.price_per_hour,
                'usage_count': lot.usage_count,
                'total_spent': float(lot.total_spent or 0)
            })
        
        return jsonify(result)
        
    except Exception as e:
        return jsonify({'message': f'Error getting favorites: {str(e)}'}), 500

# ==========================
# Get User's Monthly Summary
# ==========================
@user_bp.route('/monthly-summary', methods=['GET'])
@jwt_required(role='user')
def get_monthly_summary():
    """Get user's monthly parking summary"""
    user_id = request.user['user_id']
    month = request.args.get('month', type=int)
    year = request.args.get('year', type=int)
    
    if not month or not year:
        now = datetime.utcnow()
        month = now.month
        year = now.year
    
    try:
        # Get the date range for the month
        start_date = datetime(year, month, 1)
        if month == 12:
            end_date = datetime(year + 1, 1, 1)
        else:
            end_date = datetime(year, month + 1, 1)
        
        # Get reservations for the month
        reservations = Reservation.query.filter(
            and_(
                Reservation.user_id == user_id,
                Reservation.parking_time >= start_date,
                Reservation.parking_time < end_date
            )
        ).all()
        
        # Calculate statistics
        total_bookings = len(reservations)
        total_spent = sum(r.cost or 0 for r in reservations)
        total_hours = 0
        
        for reservation in reservations:
            if reservation.leaving_time and reservation.parking_time:
                duration = (reservation.leaving_time - reservation.parking_time).total_seconds() / 3600
                total_hours += duration
        
        # Get lot usage for the month
        lot_usage = {}
        for reservation in reservations:
            lot = ParkingLot.query.get(reservation.spot.lot_id) if reservation.spot else None
            if lot:
                if lot.name not in lot_usage:
                    lot_usage[lot.name] = {'bookings': 0, 'amount': 0}
                lot_usage[lot.name]['bookings'] += 1
                lot_usage[lot.name]['amount'] += reservation.cost or 0
        
        return jsonify({
            'month': month,
            'year': year,
            'total_bookings': total_bookings,
            'total_spent': float(total_spent),
            'total_hours': round(total_hours, 2),
            'lot_usage': [{'name': k, 'bookings': v['bookings'], 'amount': v['amount']} for k, v in lot_usage.items()]
        })
        
    except Exception as e:
        return jsonify({'message': f'Error getting monthly summary: {str(e)}'}), 500
