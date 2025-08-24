#!/usr/bin/env python3
"""
Cache monitoring script for the Vehicle Parking App
"""

import redis
import json
import time
from datetime import datetime

def connect_to_redis():
    """Connect to Redis cache"""
    try:
        # Connect to Redis (adjust URL as needed)
        r = redis.Redis.from_url('redis://localhost:6379/1', decode_responses=True)
        r.ping()  # Test connection
        return r
    except Exception as e:
        print(f"Failed to connect to Redis: {e}")
        return None

def get_cache_stats(redis_client):
    """Get cache statistics"""
    try:
        # Get all keys with the parking app prefix
        keys = redis_client.keys('parking_app_*')
        
        stats = {
            'total_keys': len(keys),
            'keys': [],
            'memory_usage': 0
        }
        
        for key in keys:
            try:
                # Get key info
                ttl = redis_client.ttl(key)
                key_type = redis_client.type(key)
                
                key_info = {
                    'key': key,
                    'type': key_type,
                    'ttl': ttl if ttl > 0 else 'no expiry',
                    'size': len(redis_client.get(key) or '')
                }
                stats['keys'].append(key_info)
                
                # Calculate memory usage (rough estimate)
                stats['memory_usage'] += key_info['size']
                
            except Exception as e:
                print(f"Error getting info for key {key}: {e}")
        
        return stats
        
    except Exception as e:
        print(f"Error getting cache stats: {e}")
        return None

def monitor_cache_performance():
    """Monitor cache performance"""
    redis_client = connect_to_redis()
    if not redis_client:
        return
    
    print("🔍 Cache Performance Monitor")
    print("=" * 50)
    
    while True:
        try:
            stats = get_cache_stats(redis_client)
            if stats:
                print(f"\n📊 Cache Status - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
                print(f"Total Keys: {stats['total_keys']}")
                print(f"Memory Usage: {stats['memory_usage']} bytes")
                
                if stats['keys']:
                    print("\n🔑 Active Cache Keys:")
                    for key_info in stats['keys']:
                        print(f"  • {key_info['key']}")
                        print(f"    Type: {key_info['type']}, TTL: {key_info['ttl']}, Size: {key_info['size']} bytes")
                
                print("\n" + "-" * 50)
            
            # Wait 30 seconds before next check
            time.sleep(30)
            
        except KeyboardInterrupt:
            print("\n🛑 Monitoring stopped by user")
            break
        except Exception as e:
            print(f"❌ Error during monitoring: {e}")
            time.sleep(30)

def clear_cache():
    """Clear all cache entries"""
    redis_client = connect_to_redis()
    if not redis_client:
        return
    
    try:
        keys = redis_client.keys('parking_app_*')
        if keys:
            redis_client.delete(*keys)
            print(f"✅ Cleared {len(keys)} cache entries")
        else:
            print("ℹ️  No cache entries to clear")
    except Exception as e:
        print(f"❌ Error clearing cache: {e}")

def show_cache_keys():
    """Show all cache keys"""
    redis_client = connect_to_redis()
    if not redis_client:
        return
    
    try:
        keys = redis_client.keys('parking_app_*')
        if keys:
            print(f"🔑 Found {len(keys)} cache keys:")
            for key in sorted(keys):
                ttl = redis_client.ttl(key)
                print(f"  • {key} (TTL: {ttl if ttl > 0 else 'no expiry'})")
        else:
            print("ℹ️  No cache keys found")
    except Exception as e:
        print(f"❌ Error showing cache keys: {e}")

if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1:
        command = sys.argv[1]
        
        if command == "monitor":
            monitor_cache_performance()
        elif command == "clear":
            clear_cache()
        elif command == "keys":
            show_cache_keys()
        elif command == "stats":
            redis_client = connect_to_redis()
            if redis_client:
                stats = get_cache_stats(redis_client)
                if stats:
                    print(json.dumps(stats, indent=2))
        else:
            print("Usage: python cache_monitor.py [monitor|clear|keys|stats]")
    else:
        print("Cache Monitor for Vehicle Parking App")
        print("Usage: python cache_monitor.py [monitor|clear|keys|stats]")
        print("\nCommands:")
        print("  monitor - Start real-time cache monitoring")
        print("  clear   - Clear all cache entries")
        print("  keys    - Show all cache keys")
        print("  stats   - Show cache statistics") 