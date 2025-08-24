"""
Cache utility functions for the Vehicle Parking App
"""
from flask import current_app
import logging

logger = logging.getLogger(__name__)

def get_cache():
    """Get the cache instance from Flask app"""
    try:
        return current_app.extensions['cache']
    except Exception as e:
        logger.error(f"Failed to get cache instance: {e}")
        return None

def cache_get(key):
    """Safely get a value from cache"""
    try:
        cache = get_cache()
        if cache:
            return cache.get(key)
    except Exception as e:
        logger.error(f"Cache get error for key {key}: {e}")
    return None

def cache_set(key, value, timeout=None):
    """Safely set a value in cache"""
    try:
        cache = get_cache()
        if cache:
            cache.set(key, value, timeout=timeout)
            return True
    except Exception as e:
        logger.error(f"Cache set error for key {key}: {e}")
    return False

def cache_delete(key):
    """Safely delete a value from cache"""
    try:
        cache = get_cache()
        if cache:
            cache.delete(key)
            return True
    except Exception as e:
        logger.error(f"Cache delete error for key {key}: {e}")
    return False

def invalidate_user_cache(user_id):
    """Invalidate all cache entries related to a specific user"""
    try:
        cache = get_cache()
        if cache:
            # Delete user-specific reservations cache
            cache.delete(f'user_reservations_{user_id}')
            logger.info(f"Invalidated cache for user {user_id}")
            return True
    except Exception as e:
        logger.error(f"Failed to invalidate user cache for {user_id}: {e}")
    return False

def invalidate_parking_lots_cache():
    """Invalidate parking lots cache"""
    try:
        cache = get_cache()
        if cache:
            cache.delete('parking_lots_all')
            logger.info("Invalidated parking lots cache")
            return True
    except Exception as e:
        logger.error(f"Failed to invalidate parking lots cache: {e}")
    return False

def invalidate_all_cache():
    """Invalidate all cache entries (use with caution)"""
    try:
        cache = get_cache()
        if cache:
            cache.clear()
            logger.info("Cleared all cache entries")
            return True
    except Exception as e:
        logger.error(f"Failed to clear cache: {e}")
    return False

# Cache key constants
CACHE_KEYS = {
    'PARKING_LOTS_ALL': 'parking_lots_all',
    'USER_RESERVATIONS': 'user_reservations_{user_id}',
    'LOT_AVAILABILITY': 'lot_availability_{lot_id}',
    'USER_PROFILE': 'user_profile_{user_id}'
}

# Cache timeout constants (in seconds)
CACHE_TIMEOUTS = {
    'PARKING_LOTS': 300,      # 5 minutes
    'USER_RESERVATIONS': 120,  # 2 minutes
    'LOT_AVAILABILITY': 60,    # 1 minute
    'USER_PROFILE': 600        # 10 minutes
} 