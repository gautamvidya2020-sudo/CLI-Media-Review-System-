"""
Check Redis connection status and display connection details.
"""

from cache import get_redis_client, get_cached, set_cached
import sys


def check_redis_connection():
    """Check and display Redis connection status."""
    print("=" * 60)
    print("REDIS CONNECTION CHECK")
    print("=" * 60)
    
    try:
        client = get_redis_client()
        
        if client is None:
            print("\n[STATUS] [X] Redis is NOT available")
            print("\n[INFO] The system will work without Redis, but caching will be disabled.")
            print("\nTo install Redis:")
            print("  Windows: Download from https://github.com/microsoftarchive/redis/releases")
            print("  Linux:   sudo apt-get install redis-server")
            print("  Mac:     brew install redis")
            print("\nTo start Redis:")
            print("  redis-server")
            return False
        
        # Test connection with ping
        client.ping()
        print("\n[STATUS] [OK] Redis is connected and available!")
        
        # Get connection info
        print("\n[CONNECTION DETAILS]")
        print("-" * 60)
        conn_info = client.connection_pool.connection_kwargs
        print(f"  Host:     {conn_info.get('host', 'localhost')}")
        print(f"  Port:     {conn_info.get('port', 6379)}")
        print(f"  Database: {conn_info.get('db', 0)}")
        print(f"  Encoding: {conn_info.get('encoding', 'utf-8')}")
        
        # Get Redis server info
        print("\n[REDIS SERVER INFO]")
        print("-" * 60)
        try:
            info = client.info('server')
            print(f"  Redis Version: {info.get('redis_version', 'Unknown')}")
            print(f"  OS:            {info.get('os', 'Unknown')}")
            print(f"  Uptime:        {info.get('uptime_in_seconds', 0)} seconds")
        except Exception as e:
            print(f"  Could not retrieve server info: {e}")
        
        # Test basic operations
        print("\n[TESTING CACHE OPERATIONS]")
        print("-" * 60)
        
        # Test set
        test_key = "connection_test_key"
        test_value = {"test": "data", "timestamp": "now"}
        print(f"  Setting test key: {test_key}")
        set_cached(test_key, test_value, expiration=10)
        
        # Test get
        print(f"  Getting test key: {test_key}")
        cached_value = get_cached(test_key)
        
        if cached_value == test_value:
            print("  [OK] Cache set/get working correctly!")
        else:
            print(f"  [FAIL] Cache test failed. Expected {test_value}, got {cached_value}")
            return False
        
        # Get cache statistics
        print("\n[CACHE STATISTICS]")
        print("-" * 60)
        try:
            db_size = client.dbsize()
            print(f"  Keys in database: {db_size}")
            
            # Get memory info
            memory_info = client.info('memory')
            used_memory = memory_info.get('used_memory_human', 'Unknown')
            print(f"  Used memory: {used_memory}")
        except Exception as e:
            print(f"  Could not retrieve statistics: {e}")
        
        print("\n" + "=" * 60)
        print("[RESULT] [OK] Redis connection is healthy and working!")
        print("=" * 60 + "\n")
        
        return True
        
    except Exception as e:
        print(f"\n[ERROR] Failed to connect to Redis: {e}")
        print("\n[INFO] The system will work without Redis, but caching will be disabled.")
        return False


if __name__ == "__main__":
    success = check_redis_connection()
    sys.exit(0 if success else 1)
