from celery import Celery
from celery_config import celery
from model import db, User, ParkingLot, Reservation, ParkingSpot
from datetime import datetime, timedelta
from flask_mail import Mail, Message
from flask import Flask, render_template_string
import requests
import csv
import io
import os
from sqlalchemy import func, and_
import json

# Initialize Flask app for tasks
app = Flask(__name__)
app.config['SECRET_KEY'] = 'your_secret_key'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///parking.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Email configuration
app.config['MAIL_SERVER'] = os.getenv('MAIL_SERVER', 'smtp.gmail.com')
app.config['MAIL_PORT'] = int(os.getenv('MAIL_PORT', 587))
app.config['MAIL_USE_TLS'] = True
app.config['MAIL_USERNAME'] = os.getenv('MAIL_USERNAME', 'your-email@gmail.com')
app.config['MAIL_PASSWORD'] = os.getenv('MAIL_PASSWORD', 'your-app-password')

mail = Mail(app)
db.init_app(app)

# Initialize the app context
with app.app_context():
    db.create_all()

# Email-only configuration (Google Chat webhooks removed)

# HTML template for monthly report
MONTHLY_REPORT_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <title>Monthly Parking Activity Report</title>
    <style>
        body { font-family: Arial, sans-serif; margin: 20px; }
        .header { background-color: #f0f0f0; padding: 20px; text-align: center; }
        .section { margin: 20px 0; padding: 15px; border: 1px solid #ddd; }
        .highlight { background-color: #e8f4f8; padding: 10px; margin: 10px 0; }
        .stats { display: flex; justify-content: space-around; margin: 20px 0; }
        .stat-box { text-align: center; padding: 15px; background-color: #f9f9f9; border-radius: 5px; }
        table { width: 100%; border-collapse: collapse; margin: 10px 0; }
        th, td { border: 1px solid #ddd; padding: 8px; text-align: left; }
        th { background-color: #f2f2f2; }
    </style>
</head>
<body>
    <div class="header">
        <h1>Monthly Parking Activity Report</h1>
        <p>Report for {{ month_year }}</p>
    </div>
    
    <div class="section">
        <h2>Summary</h2>
        <div class="stats">
            <div class="stat-box">
                <h3>{{ total_bookings }}</h3>
                <p>Total Bookings</p>
            </div>
            <div class="stat-box">
                <h3>${{ total_spent }}</h3>
                <p>Total Spent</p>
            </div>
            <div class="stat-box">
                <h3>{{ most_used_lot }}</h3>
                <p>Most Used Lot</p>
            </div>
        </div>
    </div>
    
    <div class="section">
        <h2>Parking Lot Usage</h2>
        <table>
            <tr>
                <th>Parking Lot</th>
                <th>Bookings</th>
                <th>Amount Spent</th>
            </tr>
            {% for lot in lot_usage %}
            <tr>
                <td>{{ lot.name }}</td>
                <td>{{ lot.bookings }}</td>
                <td>${{ lot.amount }}</td>
            </tr>
            {% endfor %}
        </table>
    </div>
    
    <div class="section">
        <h2>Recent Bookings</h2>
        <table>
            <tr>
                <th>Date</th>
                <th>Parking Lot</th>
                <th>Spot</th>
                <th>Duration</th>
                <th>Cost</th>
            </tr>
            {% for booking in recent_bookings %}
            <tr>
                <td>{{ booking.date }}</td>
                <td>{{ booking.lot_name }}</td>
                <td>{{ booking.spot_number }}</td>
                <td>{{ booking.duration }}</td>
                <td>${{ booking.cost }}</td>
            </tr>
            {% endfor %}
        </table>
    </div>
    
    <div class="section">
        <p>Thank you for using our parking service!</p>
    </div>
</body>
</html>
"""

@celery.task
def send_daily_reminders():
    """Send daily reminders to users who haven't visited or when new parking lots are created"""
    with app.app_context():
        try:
            # Get users who haven't made any reservations in the last 7 days
            week_ago = datetime.utcnow() - timedelta(days=7)
            inactive_users = User.query.filter(
                ~User.id.in_(
                    db.session.query(Reservation.user_id)
                    .filter(Reservation.parking_time >= week_ago)
                    .distinct()
                )
            ).all()
            
            # Get users who haven't made any reservations at all
            users_with_no_reservations = User.query.filter(
                ~User.id.in_(
                    db.session.query(Reservation.user_id).distinct()
                )
            ).all()
            
            # Combine both lists and remove duplicates
            users_to_remind = list(set(inactive_users + users_with_no_reservations))
            
            for user in users_to_remind:
                send_reminder_to_user(user, "inactive")
            
            # Check for new parking lots created in the last 24 hours
            day_ago = datetime.utcnow() - timedelta(days=1)
            # Note: We don't have a created_at field in ParkingLot model
            # This would need to be added to track when lots are created
            
            print(f"Daily reminders sent to {len(users_to_remind)} users")
            return {"status": "success", "users_reminded": len(users_to_remind)}
            
        except Exception as e:
            print(f"Error sending daily reminders: {e}")
            return {"status": "error", "message": str(e)}

@celery.task
def send_monthly_reports():
    """Send monthly activity reports to all users"""
    with app.app_context():
        try:
            # Get the current month (for testing - change back to previous month for production)
            now = datetime.utcnow()
            current_month = now.month
            current_year = now.year
            
            # Get all users
            users = User.query.all()
            
            print(f"Found {len(users)} users in database:")
            for user in users:
                print(f"  - {user.username} ({user.email})")
            
            print(f"\nSending monthly reports to:")
            for user in users:
                print(f"  📧 Sending to: {user.email}")
                generate_and_send_monthly_report(user, current_month, current_year)
            
            print(f"\n✅ Monthly reports sent to {len(users)} users")
            return {"status": "success", "reports_sent": len(users)}
            
        except Exception as e:
            print(f"Error sending monthly reports: {e}")
            return {"status": "error", "message": str(e)}

@celery.task
def export_user_csv(user_id):
    """Export user's parking history as CSV"""
    with app.app_context():
        try:
            user = User.query.get(user_id)
            if not user:
                return {"status": "error", "message": "User not found"}
            
            print(f"📊 Starting CSV export for user: {user.username} ({user.email})")
            
            # Get all reservations for the user
            reservations = Reservation.query.filter_by(user_id=user_id).order_by(Reservation.parking_time.desc()).all()
            
            print(f"📈 Found {len(reservations)} reservations for CSV export")
            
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
            
            csv_content = output.getvalue()
            output.close()
            
            print(f"✅ CSV generated with {len(reservations)} records")
            
            # Send email with CSV attachment
            send_csv_email(user, csv_content)
            
            return {"status": "success", "csv_generated": True, "records_count": len(reservations)}
            
        except Exception as e:
            print(f"❌ Error exporting CSV for user {user_id}: {e}")
            return {"status": "error", "message": str(e)}

def send_reminder_to_user(user, reminder_type):
    """Send reminder to a specific user via email"""
    try:
        if reminder_type == "inactive":
            message = f"Hi {user.username},\n\nIt's been a while since you last used our parking service. Don't forget to book your parking spot if you need one!\n\nBest regards,\nParking App Team"
        else:
            message = f"Hi {user.username},\n\nNew parking lots have been added to our service. Check them out and book your spot!\n\nBest regards,\nParking App Team"
        
        # Send email
        if app.config['MAIL_USERNAME'] != 'your-email@gmail.com':
            msg = Message(
                subject="Parking Reminder",
                sender=app.config['MAIL_USERNAME'],
                recipients=[user.email]
            )
            msg.body = message
            mail.send(msg)
            print(f"Email reminder sent to {user.email}")
        else:
            print(f"Email not configured - reminder would be sent to {user.email}")
        
    except Exception as e:
        print(f"Error sending reminder to {user.email}: {e}")

def generate_and_send_monthly_report(user, month, year):
    """Generate and send monthly report for a specific user"""
    try:
        print(f"    📊 Generating report for {user.username} ({user.email})...")
        
        # Get the date range for the month
        start_date = datetime(year, month, 1)
        if month == 12:
            end_date = datetime(year + 1, 1, 1)
        else:
            end_date = datetime(year, month + 1, 1)
        
        # Get user's reservations for the month
        reservations = Reservation.query.filter(
            and_(
                Reservation.user_id == user.id,
                Reservation.parking_time >= start_date,
                Reservation.parking_time < end_date
            )
        ).all()
        
        if not reservations:
            print(f"    ⚠️  No activity for {user.email} in {month}/{year} - skipping report")
            return  # No activity to report
        
        print(f"    📈 Found {len(reservations)} reservations for {user.email}")
        
        # Calculate statistics
        total_bookings = len(reservations)
        total_spent = sum(r.cost or 0 for r in reservations)
        
        # Get lot usage statistics
        lot_usage = {}
        for reservation in reservations:
            lot = ParkingLot.query.get(reservation.spot.lot_id) if reservation.spot else None
            if lot:
                if lot.name not in lot_usage:
                    lot_usage[lot.name] = {'bookings': 0, 'amount': 0}
                lot_usage[lot.name]['bookings'] += 1
                lot_usage[lot.name]['amount'] += reservation.cost or 0
        
        most_used_lot = max(lot_usage.items(), key=lambda x: x[1]['bookings'])[0] if lot_usage else 'None'
        
        # Prepare recent bookings data
        recent_bookings = []
        for reservation in reservations[:10]:  # Last 10 bookings
            lot = ParkingLot.query.get(reservation.spot.lot_id) if reservation.spot else None
            duration = 0
            if reservation.leaving_time and reservation.parking_time:
                duration = (reservation.leaving_time - reservation.parking_time).total_seconds() / 3600
            
            recent_bookings.append({
                'date': reservation.parking_time.strftime('%Y-%m-%d'),
                'lot_name': lot.name if lot else 'N/A',
                'spot_number': reservation.spot.spot_number if reservation.spot else 'N/A',
                'duration': f"{round(duration, 1)} hours",
                'cost': reservation.cost or 0
            })
        
        # Generate HTML report
        month_names = ['January', 'February', 'March', 'April', 'May', 'June',
                      'July', 'August', 'September', 'October', 'November', 'December']
        month_year = f"{month_names[month-1]} {year}"
        
        html_content = render_template_string(
            MONTHLY_REPORT_TEMPLATE,
            month_year=month_year,
            total_bookings=total_bookings,
            total_spent=total_spent,
            most_used_lot=most_used_lot,
            lot_usage=[{'name': k, 'bookings': v['bookings'], 'amount': v['amount']} for k, v in lot_usage.items()],
            recent_bookings=recent_bookings
        )
        
        # Send email
        if app.config['MAIL_USERNAME'] != 'your-email@gmail.com':
            msg = Message(
                subject=f"Monthly Parking Report - {month_year}",
                sender=app.config['MAIL_USERNAME'],
                recipients=[user.email]
            )
            msg.html = html_content
            mail.send(msg)
            print(f"    ✅ Email sent to {user.email}")
        else:
            print(f"    ❌ Email not configured - would send to {user.email}")
        
    except Exception as e:
        print(f"    ❌ Error generating monthly report for {user.email}: {e}")

def send_csv_email(user, csv_content):
    """Send CSV export email to user"""
    try:
        if app.config['MAIL_USERNAME'] != 'your-email@gmail.com':
            msg = Message(
                subject="Your Parking History Export",
                sender=app.config['MAIL_USERNAME'],
                recipients=[user.email]
            )
            msg.body = f"Hi {user.username},\n\nPlease find your parking history export attached.\n\nBest regards,\nParking App Team"
            
            # Attach CSV
            msg.attach(
                "parking_history.csv",
                "text/csv",
                csv_content
            )
            
            mail.send(msg)
        
        print(f"CSV export sent to {user.email}")
        
    except Exception as e:
        print(f"Error sending CSV export to {user.email}: {e}")

# Task to manually trigger daily reminders (for testing)
@celery.task
def trigger_daily_reminders():
    return send_daily_reminders()

# Task to manually trigger monthly reports (for testing)
@celery.task
def trigger_monthly_reports():
    return send_monthly_reports() 