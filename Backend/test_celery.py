#!/usr/bin/env python3
"""
Test script to verify Celery and Redis setup
"""

import os
import sys
from dotenv import load_dotenv

# Add current directory to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

load_dotenv()

def test_redis_connection():
    """Test Redis connection"""
    try:
        import redis
        r = redis.Redis(host='localhost', port=6379, db=0)
        result = r.ping()
        print("✅ Redis connection: SUCCESS")
        return True
    except Exception as e:
        print(f"❌ Redis connection: FAILED - {e}")
        return False

def test_celery_import():
    """Test Celery import and configuration"""
    try:
        from tasks import celery
        print("✅ Celery import: SUCCESS")
        return True
    except Exception as e:
        print(f"❌ Celery import: FAILED - {e}")
        return False

def test_flask_app():
    """Test Flask app configuration"""
    try:
        from tasks import app
        print("✅ Flask app: SUCCESS")
        return True
    except Exception as e:
        print(f"❌ Flask app: FAILED - {e}")
        return False

def test_database():
    """Test database connection"""
    try:
        from model import db, User
        from tasks import app
        
        with app.app_context():
            # Try to query the database
            user_count = User.query.count()
            print(f"✅ Database connection: SUCCESS (Found {user_count} users)")
        return True
    except Exception as e:
        print(f"❌ Database connection: FAILED - {e}")
        return False

def test_celery_task():
    """Test if we can create a simple Celery task"""
    try:
        from tasks import celery
        
        @celery.task
        def test_task():
            return "Hello from Celery!"
        
        print("✅ Celery task creation: SUCCESS")
        return True
    except Exception as e:
        print(f"❌ Celery task creation: FAILED - {e}")
        return False

def main():
    """Run all tests"""
    print("🧪 Testing Celery and Redis Setup")
    print("=" * 40)
    
    tests = [
        ("Redis Connection", test_redis_connection),
        ("Celery Import", test_celery_import),
        ("Flask App", test_flask_app),
        ("Database", test_database),
        ("Celery Task", test_celery_task),
    ]
    
    results = []
    for test_name, test_func in tests:
        print(f"\n🔍 Testing {test_name}...")
        try:
            result = test_func()
            results.append((test_name, result))
        except Exception as e:
            print(f"❌ {test_name}: ERROR - {e}")
            results.append((test_name, False))
    
    print("\n" + "=" * 40)
    print("📊 Test Results Summary:")
    print("=" * 40)
    
    passed = 0
    total = len(results)
    
    for test_name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{test_name}: {status}")
        if result:
            passed += 1
    
    print(f"\nOverall: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed! Your setup is ready.")
        print("\nNext steps:")
        print("1. Start Flask app: python app.py")
        print("2. Start Celery worker: python run_celery.py worker")
    else:
        print("⚠️  Some tests failed. Please check the errors above.")
        
        if not any(name == "Redis Connection" and result for name, result in results):
            print("\n💡 Redis is not running. Start it with:")
            print("   docker run -d --name redis-server -p 6379:6379 redis:latest")

if __name__ == "__main__":
    main() 