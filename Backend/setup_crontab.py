#!/usr/bin/env python3
"""
Script to set up crontab entries for the parking app scheduled jobs
"""

import os
import sys
import subprocess
from pathlib import Path

def get_script_path():
    """Get the absolute path to the scheduled_jobs.py script"""
    current_dir = Path(__file__).parent.absolute()
    return current_dir / "scheduled_jobs.py"

def get_python_path():
    """Get the Python executable path"""
    return sys.executable

def setup_crontab():
    """Set up crontab entries for the scheduled jobs"""
    
    script_path = get_script_path()
    python_path = get_python_path()
    
    print("Setting up crontab for parking app scheduled jobs...")
    print(f"Script path: {script_path}")
    print(f"Python path: {python_path}")
    print()
    
    # Crontab entries
    crontab_entries = [
        # Daily reminders at 6:00 PM (18:00) every day
        f"0 18 * * * {python_path} {script_path} daily-reminders >> /var/log/parking_daily_reminders.log 2>&1",
        
        # Monthly reports on the 1st day of every month at 9:00 AM
        f"0 9 1 * * {python_path} {script_path} monthly-reports >> /var/log/parking_monthly_reports.log 2>&1",
        

    ]
    
    print("Crontab entries to be added:")
    print("=" * 50)
    for entry in crontab_entries:
        print(entry)
    print("=" * 50)
    print()
    
    # Ask for confirmation
    response = input("Do you want to add these entries to your crontab? (y/n): ")
    if response.lower() != 'y':
        print("Crontab setup cancelled.")
        return
    
    try:
        # Get current crontab
        result = subprocess.run(['crontab', '-l'], capture_output=True, text=True)
        current_crontab = result.stdout if result.returncode == 0 else ""
        
        # Add new entries
        new_crontab = current_crontab.strip() + "\n\n# Parking App Scheduled Jobs\n"
        for entry in crontab_entries:
            new_crontab += entry + "\n"
        
        # Write to temporary file
        temp_file = "/tmp/parking_crontab"
        with open(temp_file, 'w') as f:
            f.write(new_crontab)
        
        # Install new crontab
        subprocess.run(['crontab', temp_file], check=True)
        
        # Clean up
        os.remove(temp_file)
        
        print("Crontab entries added successfully!")
        print()
        print("Current crontab:")
        subprocess.run(['crontab', '-l'])
        
    except subprocess.CalledProcessError as e:
        print(f"Error setting up crontab: {e}")
    except Exception as e:
        print(f"Unexpected error: {e}")

def remove_crontab():
    """Remove parking app crontab entries"""
    
    try:
        # Get current crontab
        result = subprocess.run(['crontab', '-l'], capture_output=True, text=True)
        if result.returncode != 0:
            print("No crontab found.")
            return
        
        current_crontab = result.stdout
        
        # Remove parking app entries
        lines = current_crontab.split('\n')
        filtered_lines = []
        skip_next = False
        
        for line in lines:
            if line.strip() == "# Parking App Scheduled Jobs":
                skip_next = True
                continue
            elif skip_next and line.strip() == "":
                skip_next = False
                continue
            elif skip_next and line.strip().startswith("#"):
                continue
            elif skip_next and "scheduled_jobs.py" in line:
                continue
            else:
                filtered_lines.append(line)
        
        new_crontab = '\n'.join(filtered_lines)
        
        # Write to temporary file
        temp_file = "/tmp/parking_crontab_clean"
        with open(temp_file, 'w') as f:
            f.write(new_crontab)
        
        # Install new crontab
        subprocess.run(['crontab', temp_file], check=True)
        
        # Clean up
        os.remove(temp_file)
        
        print("Parking app crontab entries removed successfully!")
        
    except subprocess.CalledProcessError as e:
        print(f"Error removing crontab entries: {e}")
    except Exception as e:
        print(f"Unexpected error: {e}")

def show_crontab():
    """Show current crontab"""
    try:
        subprocess.run(['crontab', '-l'])
    except subprocess.CalledProcessError:
        print("No crontab found.")

if __name__ == "__main__":
    if len(sys.argv) > 1:
        command = sys.argv[1].lower()
        
        if command == "setup":
            setup_crontab()
        elif command == "remove":
            remove_crontab()
        elif command == "show":
            show_crontab()
        else:
            print("Usage: python setup_crontab.py [setup|remove|show]")
            print("  setup  - Set up crontab entries for scheduled jobs")
            print("  remove - Remove parking app crontab entries")
            print("  show   - Show current crontab")
    else:
        print("Usage: python setup_crontab.py [setup|remove|show]")
        print("  setup  - Set up crontab entries for scheduled jobs")
        print("  remove - Remove parking app crontab entries")
        print("  show   - Show current crontab") 