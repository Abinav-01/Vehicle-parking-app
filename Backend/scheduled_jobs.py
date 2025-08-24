#!/usr/bin/env python3
"""
Scheduled jobs for the parking app that can be called by crontab
"""

import os
import sys
from datetime import datetime
from dotenv import load_dotenv

# Add the current directory to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

load_dotenv()

def run_daily_reminders():
    """Run daily reminders job"""
    try:
        from tasks import send_daily_reminders
        
        print(f"[{datetime.now()}] Starting daily reminders job...")
        result = send_daily_reminders()
        print(f"[{datetime.now()}] Daily reminders job completed: {result}")
        return result
    except Exception as e:
        print(f"[{datetime.now()}] Error in daily reminders job: {e}")
        return {"status": "error", "message": str(e)}

def run_monthly_reports():
    """Run monthly reports job"""
    try:
        from tasks import send_monthly_reports
        
        print(f"[{datetime.now()}] Starting monthly reports job...")
        result = send_monthly_reports()
        print(f"[{datetime.now()}] Monthly reports job completed: {result}")
        return result
    except Exception as e:
        print(f"[{datetime.now()}] Error in monthly reports job: {e}")
        return {"status": "error", "message": str(e)}

def run_test_monthly_reports():
    """Run monthly reports for current month (for testing)"""
    try:
        from tasks import generate_and_send_monthly_report
        from model import User
        from datetime import datetime
        
        print(f"[{datetime.now()}] Starting test monthly reports job...")
        
        # Get current month
        now = datetime.utcnow()
        current_month = now.month
        current_year = now.year
        
        # Get all users
        users = User.query.all()
        
        print(f"Found {len(users)} users in database:")
        for user in users:
            print(f"  - {user.username} ({user.email})")
        
        print(f"\nSending test monthly reports for {current_month}/{current_year}:")
        for user in users:
            print(f"  📧 Sending to: {user.email}")
            generate_and_send_monthly_report(user, current_month, current_year)
        
        print(f"\n✅ Test monthly reports completed for {len(users)} users")
        return {"status": "success", "reports_sent": len(users)}
        
    except Exception as e:
        print(f"[{datetime.now()}] Error in test monthly reports job: {e}")
        return {"status": "error", "message": str(e)}



if __name__ == "__main__":
    if len(sys.argv) > 1:
        job_type = sys.argv[1].lower()
        
        if job_type == "daily-reminders":
            run_daily_reminders()
        elif job_type == "monthly-reports":
            run_monthly_reports()
        elif job_type == "test-monthly-reports":
            run_test_monthly_reports()
        else:
            print("Usage: python scheduled_jobs.py [daily-reminders|monthly-reports|test-monthly-reports]")
            sys.exit(1)
    else:
        print("Usage: python scheduled_jobs.py [daily-reminders|monthly-reports|test-monthly-reports]")
        sys.exit(1) 