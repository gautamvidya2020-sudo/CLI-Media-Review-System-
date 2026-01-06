"""
Test script for Redis caching functionality.
Tests cache operations with and without Redis.
"""

import time
from cache import get_cached, set_cached, clear_cache, get_redis_client
from review_service import search_media, get_top_rated, get_recommendations


def test_basic_cache_operations():
    """Test basic cache get/set operations."""
    print("\n" + "="*60)
    print("TEST 1: Basic Cache Operations")
    print("="*60)
    
    # Clear cache first
    clear_cache()
    
    # Test set and get
    test_key = "test_key_1"
    test_value = {"name": "Test", "value": 123}
    
    print(f"\nSetting cache: key='{test_key}', value={test_value}")
    set_cached(test_key, test_value, expiration=10)
    
    print(f"Getting cache: key='{test_key}'")
    cached_value = get_cached(test_key)
    
    if cached_value == test_value:
        print("[PASS] Cache get/set working correctly!")
    else:
        print(f"[FAIL] Expected {test_value}, got {cached_value}")
    
    # Test non-existent key
    print(f"\nGetting non-existent key: 'non_existent'")
    result = get_cached("non_existent")
    if result is None:
        print("[PASS] Non-existent key returns None correctly!")
    else:
        print(f"[FAIL] Expected None, got {result}")


def test_cache_expiration():
    """Test cache expiration."""
    print("\n" + "="*60)
    print("TEST 2: Cache Expiration")
    print("="*60)
    
    test_key = "test_expiration"
    test_value = {"data": "expires_in_2_seconds"}
    
    print(f"\nSetting cache with 2 second expiration: key='{test_key}'")
    set_cached(test_key, test_value, expiration=2)
    
    # Immediately get - should be cached
    print("Getting immediately (should be cached)...")
    result = get_cached(test_key)
    if result == test_value:
        print("[PASS] Value retrieved immediately from cache!")
    else:
        print(f"[FAIL] Expected {test_value}, got {result}")
    
    # Wait for expiration
    print("\nWaiting 3 seconds for cache to expire...")
    time.sleep(3)
    
    # Get after expiration - should be None
    print("Getting after expiration (should be None)...")
    result = get_cached(test_key)
    if result is None:
        print("[PASS] Cache expired correctly!")
    else:
        print(f"[FAIL] Expected None after expiration, got {result}")


def test_search_media_caching():
    """Test caching in search_media function."""
    print("\n" + "="*60)
    print("TEST 3: Search Media Caching")
    print("="*60)
    
    search_term = "Dangal"
    
    # Clear cache first
    clear_cache(f"search_{search_term.lower()}")
    
    print(f"\nFirst search for '{search_term}' (should query database)...")
    start_time = time.time()
    result1 = search_media(search_term)
    time1 = time.time() - start_time
    print(f"Results: {result1}")
    print(f"Time taken: {time1:.4f} seconds")
    
    print(f"\nSecond search for '{search_term}' (should use cache)...")
    start_time = time.time()
    result2 = search_media(search_term)
    time2 = time.time() - start_time
    print(f"Results: {result2}")
    print(f"Time taken: {time2:.4f} seconds")
    
    if result1 == result2:
        print("[PASS] Search results match!")
        if time2 < time1:
            print("[PASS] Cached search is faster!")
        else:
            print("[INFO] Cache may not be significantly faster (both queries are fast)")
    else:
        print(f"[FAIL] Results don't match: {result1} vs {result2}")


def test_top_rated_caching():
    """Test caching in get_top_rated function."""
    print("\n" + "="*60)
    print("TEST 4: Top Rated Media Caching")
    print("="*60)
    
    # Clear cache first
    clear_cache("top_rated")
    
    print("\nFirst call to get_top_rated (should query database)...")
    start_time = time.time()
    result1 = get_top_rated()
    time1 = time.time() - start_time
    print(f"Results: {len(result1)} items")
    print(f"Time taken: {time1:.4f} seconds")
    
    print("\nSecond call to get_top_rated (should use cache)...")
    start_time = time.time()
    result2 = get_top_rated()
    time2 = time.time() - start_time
    print(f"Results: {len(result2)} items")
    print(f"Time taken: {time2:.4f} seconds")
    
    if result1 == result2:
        print("[PASS] Top rated results match!")
        if time2 < time1:
            print("[PASS] Cached query is faster!")
    else:
        print(f"[FAIL] Results don't match")


def test_cache_clearing():
    """Test cache clearing functionality."""
    print("\n" + "="*60)
    print("TEST 5: Cache Clearing")
    print("="*60)
    
    # Set multiple cache entries
    set_cached("key1", {"data": 1})
    set_cached("key2", {"data": 2})
    set_cached("key3", {"data": 3})
    
    print("\nSet 3 cache entries: key1, key2, key3")
    
    # Verify they exist
    if get_cached("key1") and get_cached("key2") and get_cached("key3"):
        print("[PASS] All cache entries set successfully!")
    else:
        print("[FAIL] Some cache entries not set")
    
    # Clear specific key
    print("\nClearing 'key2'...")
    clear_cache("key2")
    
    if get_cached("key1") and not get_cached("key2") and get_cached("key3"):
        print("[PASS] Specific key cleared correctly!")
    else:
        print("[FAIL] Specific key clearing failed")
    
    # Clear all cache
    print("\nClearing all cache...")
    clear_cache()
    
    if not get_cached("key1") and not get_cached("key3"):
        print("[PASS] All cache cleared successfully!")
    else:
        print("[FAIL] Cache clearing failed")


def test_redis_connection():
    """Test Redis connection status."""
    print("\n" + "="*60)
    print("TEST 0: Redis Connection Status")
    print("="*60)
    
    client = get_redis_client()
    if client:
        try:
            client.ping()
            print("[INFO] Redis is connected and available!")
            print(f"[INFO] Redis server: {client.connection_pool.connection_kwargs}")
            return True
        except Exception as e:
            print(f"[WARNING] Redis connection error: {e}")
            return False
    else:
        print("[INFO] Redis is not available. Caching will be disabled.")
        print("[INFO] System will work without Redis, but caching features won't be active.")
        return False


def main():
    """Run all cache tests."""
    print("\n" + "="*60)
    print("REDIS CACHING TEST SUITE")
    print("="*60)
    
    # Check Redis connection
    redis_available = test_redis_connection()
    
    if not redis_available:
        print("\n[NOTE] Running tests without Redis - cache operations will be skipped")
        print("[NOTE] Install and start Redis to test full caching functionality")
        print("\nTo install Redis:")
        print("  Windows: Download from https://github.com/microsoftarchive/redis/releases")
        print("  Linux: sudo apt-get install redis-server")
        print("  Mac: brew install redis")
        print("\nTo start Redis:")
        print("  redis-server")
    
    # Run tests
    test_basic_cache_operations()
    
    if redis_available:
        test_cache_expiration()
        test_search_media_caching()
        test_top_rated_caching()
        test_cache_clearing()
    else:
        print("\n[SKIP] Skipping Redis-dependent tests (expiration, search caching, etc.)")
    
    print("\n" + "="*60)
    print("TEST SUITE COMPLETE")
    print("="*60 + "\n")


if __name__ == "__main__":
    main()
