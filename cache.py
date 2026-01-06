"""
Redis caching implementation for frequently accessed data.
"""

import redis
import json

# Redis client instance
redis_client = None


def get_redis_client():
    """Get or create Redis client connection."""
    global redis_client
    if redis_client is None:
        try:
            redis_client = redis.Redis(
                host='localhost',
                port=6379,
                db=0,
                decode_responses=True
            )
            # Test connection
            redis_client.ping()
        except redis.ConnectionError:
            print("Warning: Redis not available. Caching disabled.")
            redis_client = None
    return redis_client


def _convert_to_tuples(obj):
    """
    Recursively convert lists to tuples to restore original data structure.
    JSON serialization converts tuples to lists, so we need to convert them back.
    For lists of lists (representing tuples), convert inner lists to tuples but keep outer as list.
    """
    if isinstance(obj, list):
        # Check if this is a list of lists/tuples (like database results)
        if obj and isinstance(obj[0], (list, tuple)):
            # This is likely a list of tuples from database - convert inner lists to tuples
            return [_convert_to_tuples(item) for item in obj]
        else:
            # This might be a single tuple that was converted to a list
            # Convert to tuple if it contains simple types
            return tuple(_convert_to_tuples(item) for item in obj)
    elif isinstance(obj, dict):
        return {key: _convert_to_tuples(value) for key, value in obj.items()}
    else:
        return obj


def get_cached(key):
    """
    Retrieve cached value by key.
    Converts lists back to tuples to maintain original data structure.
    
    Args:
        key (str): Cache key
        
    Returns:
        Any: Cached value or None if not found
    """
    client = get_redis_client()
    if client is None:
        return None
    
    try:
        value = client.get(key)
        if value:
            print("[CACHE HIT] Fetched from cache memory")
            decoded = json.loads(value)
            # Convert lists back to tuples to restore original structure
            return _convert_to_tuples(decoded)
    except (json.JSONDecodeError, redis.RedisError):
        return None
    return None


def set_cached(key, value, expiration=60):
    """
    Set a value in cache with expiration.
    
    Args:
        key (str): Cache key
        value (Any): Value to cache (must be JSON serializable)
        expiration (int): Expiration time in seconds (default: 60)
    """
    client = get_redis_client()
    if client is None:
        return
    
    try:
        client.set(key, json.dumps(value), ex=expiration)
    except (TypeError, redis.RedisError):
        pass


def clear_cache(key=None):
    """
    Clear cache entry or all cache.
    
    Args:
        key (str, optional): Specific key to clear. If None, clears all.
    """
    client = get_redis_client()
    if client is None:
        return
    
    try:
        if key:
            client.delete(key)
        else:
            client.flushdb()
    except redis.RedisError:
        pass
