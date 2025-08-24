#!/usr/bin/env python3
"""
Script to run Celery worker and beat scheduler for the parking app
"""

import os
import sys
import subprocess
import time
from dotenv import load_dotenv

load_dotenv()

def run_celery_worker():
    """Run the Celery worker"""
    print("Starting Celery worker...")
    print("Make sure Redis is running first!")
    print("If using Docker: docker run -d --name redis-server -p 6379:6379 redis:latest")
    print()
    
    # Change to the correct directory
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    
    cmd = [
        sys.executable, "-m", "celery", "-A", "tasks.celery", "worker",
        "--loglevel=info",
        "--concurrency=2"
    ]
    
    try:
        subprocess.run(cmd, check=True)
    except KeyboardInterrupt:
        print("\nCelery worker stopped.")
    except subprocess.CalledProcessError as e:
        print(f"Error running Celery worker: {e}")
        print("Make sure Redis is running and accessible at localhost:6379")

def run_both():
    """Run both worker and beat scheduler in separate processes"""
    print("Starting Celery worker...")
    print("Note: Scheduled jobs are now handled by crontab instead of Celery beat.")
    
    # Change to the correct directory
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    
    # Start worker
    worker_cmd = [
        sys.executable, "-m", "celery", "-A", "tasks.celery", "worker",
        "--loglevel=info",
        "--concurrency=2"
    ]
    
    try:
        # Start worker process
        worker_process = subprocess.Popen(worker_cmd)
        print("Celery worker started with PID:", worker_process.pid)
        print("Worker is running. Press Ctrl+C to stop.")
        
        # Wait for worker process
        worker_process.wait()
            
    except KeyboardInterrupt:
        print("\nStopping worker...")
        worker_process.terminate()
        worker_process.wait()
        print("Worker stopped.")

if __name__ == "__main__":
    if len(sys.argv) > 1:
        command = sys.argv[1].lower()
        
        if command == "worker":
            run_celery_worker()
        elif command == "both":
            run_both()
        else:
            print("Usage: python run_celery.py [worker|both]")
            print("  worker - Run only the Celery worker")
            print("  both   - Run the Celery worker (same as worker)")
            print("  Note: Scheduled jobs are now handled by crontab")
    else:
        print("Usage: python run_celery.py [worker|both]")
        print("  worker - Run only the Celery worker")
        print("  both   - Run the Celery worker (same as worker)")
        print("  Note: Scheduled jobs are now handled by crontab") 