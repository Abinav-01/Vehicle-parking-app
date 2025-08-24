#!/usr/bin/env python3
"""
Test script to demonstrate CSV export functionality
"""

import os
import sys
from dotenv import load_dotenv

# Add current directory to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

load_dotenv()

def test_csv_export():
    """Test CSV export for a user"""
    try:
        from tasks import export_user_csv
        from model import User
        from app import app
        
        with app.app_context():
            # Find a user to test with
            user = User.query.first()
            if not user:
                print("❌ No users found in database!")
                return
            
            print(f"🧪 Testing CSV export for user: {user.username} ({user.email})")
            
            # Trigger CSV export
            result = export_user_csv(user.id)
            
            print(f"📊 Export result: {result}")
            
            if result.get('status') == 'success':
                print("✅ CSV export completed successfully!")
                print(f"📈 Records exported: {result.get('records_count', 0)}")
                print(f"📧 Check email at: {user.email}")
            else:
                print(f"❌ CSV export failed: {result.get('message', 'Unknown error')}")
                
    except Exception as e:
        print(f"❌ Error testing CSV export: {e}")

def create_test_data():
    """Create test parking data for demonstration"""
    try:
        from model import User, ParkingLot, ParkingSpot, Reservation, db
        from app import app
        from datetime import datetime, timedelta
        
        with app.app_context():
            print("🔧 Creating test data...")
            
            # Get or create a parking lot
            lot = ParkingLot.query.first()
            if not lot:
                lot = ParkingLot(
                    name='Downtown Parking',
                    address='123 Main Street',
                    price_per_hour=15.0,
                    number_of_spots=10
                )
                db.session.add(lot)
                db.session.commit()
                
                # Create parking spots
                for i in range(1, 11):
                    spot = ParkingSpot(lot_id=lot.id, spot_number=str(i))
                    db.session.add(spot)
                db.session.commit()
                print("✅ Created parking lot with 10 spots")
            
            # Get user
            user = User.query.filter_by(email='abinavsankar01@gmail.com').first()
            if not user:
                print("❌ User not found! Please create a user first.")
                return
            
            # Create some test reservations
            spot = ParkingSpot.query.filter_by(lot_id=lot.id).first()
            if spot:
                # Create reservations for the last 30 days
                for i in range(5):
                    parking_time = datetime.utcnow() - timedelta(days=i*3, hours=2)
                    leaving_time = parking_time + timedelta(hours=3)
                    
                    reservation = Reservation(
                        spot_id=spot.id,
                        user_id=user.id,
                        parking_time=parking_time,
                        leaving_time=leaving_time,
                        cost=45.0,  # 3 hours * $15
                        remarks=f'Test Vehicle {i+1}'
                    )
                    db.session.add(reservation)
                
                db.session.commit()
                print("✅ Created 5 test reservations")
            else:
                print("❌ No parking spots available")
                
    except Exception as e:
        print(f"❌ Error creating test data: {e}")

def show_user_data():
    """Show current user and reservation data"""
    try:
        from model import User, Reservation
        from app import app
        
        with app.app_context():
            users = User.query.all()
            print("👥 Users in database:")
            for user in users:
                reservations = Reservation.query.filter_by(user_id=user.id).all()
                print(f"  - {user.username} ({user.email}) - {len(reservations)} reservations")
                
                if reservations:
                    print("    Recent reservations:")
                    for res in reservations[:3]:
                        print(f"      * {res.parking_time.strftime('%Y-%m-%d')} - ${res.cost or 0}")
                print()
                
    except Exception as e:
        print(f"❌ Error showing user data: {e}")

def main():
    """Main test function"""
    print("🧪 CSV Export Test Suite")
    print("=" * 40)
    
    print("\n1. Current user data:")
    show_user_data()
    
    print("\n2. Creating test data...")
    create_test_data()
    
    print("\n3. Updated user data:")
    show_user_data()
    
    print("\n4. Testing CSV export...")
    test_csv_export()
    
    print("\n" + "=" * 40)
    print("🎉 Test completed!")

if __name__ == "__main__":
    main() 