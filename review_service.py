"""
Core review service with multithreading support.
"""

from database import get_connection
from observer import ReviewSubject
from cache import get_cached, set_cached, clear_cache
import threading

# Global review subject for notifications
review_subject = ReviewSubject()

# Thread lock for concurrent review submissions
lock = threading.Lock()


def add_user(name):
    """
    Add a new user to the system.
    
    Args:
        name (str): User name
        
    Returns:
        int: User ID
    """
    conn = get_connection()
    cur = conn.cursor()
    
    try:
        cur.execute("INSERT INTO users (name) VALUES (?)", (name,))
        conn.commit()
        user_id = cur.lastrowid
    except Exception as e:
        conn.rollback()
        raise e
    finally:
        conn.close()
    
    return user_id


def get_user_id(name):
    """
    Get user ID by name, create if doesn't exist.
    
    Args:
        name (str): User name
        
    Returns:
        int: User ID
    """
    conn = get_connection()
    cur = conn.cursor()
    
    cur.execute("SELECT id FROM users WHERE name = ?", (name,))
    result = cur.fetchone()
    
    if result:
        user_id = result[0]
    else:
        user_id = add_user(name)
    
    conn.close()
    return user_id


def add_review(user_id, media_id, rating, comment):
    """
    Add a review with thread-safe operations.
    
    Args:
        user_id (int): User ID
        media_id (int): Media ID
        rating (int): Rating (1-5)
        comment (str): Review comment
    """
    with lock:
        conn = get_connection()
        cur = conn.cursor()
        
        try:
            cur.execute(
                "INSERT INTO reviews (user_id, media_id, rating, comment) VALUES (?, ?, ?, ?)",
                (user_id, media_id, int(rating), comment)
            )
            conn.commit()
            
            # Clear relevant caches
            clear_cache("top_rated")
            clear_cache(f"media_{media_id}_reviews")
            
        except Exception as e:
            conn.rollback()
            raise e
        finally:
            conn.close()
    
    # Notify observers (outside lock to avoid blocking)
    review_subject.notify(f"New review added for Media ID {media_id} (Rating: {rating}/5)")


def get_all_media():
    """
    Get all media items.
    
    Returns:
        list: List of tuples (id, title, type)
    """
    conn = get_connection()
    cur = conn.cursor()
    
    cur.execute("SELECT id, title, type FROM media ORDER BY id")
    result = cur.fetchall()
    conn.close()
    
    return result


def search_media(title):
    """
    Search media by title.
    
    Args:
        title (str): Search term
        
    Returns:
        list: List of tuples (id, title, type)
    """
    cache_key = f"search_{title.lower()}"
    cached = get_cached(cache_key)
    if cached:
        return cached
    
    conn = get_connection()
    cur = conn.cursor()
    
    cur.execute(
        "SELECT id, title, type FROM media WHERE title LIKE ? ORDER BY title",
        (f'%{title}%',)
    )
    result = cur.fetchall()
    conn.close()
    
    set_cached(cache_key, result, expiration=30)
    return result


def get_top_rated(limit=5):
    """
    Get top-rated media.
    
    Args:
        limit (int): Number of results to return
        
    Returns:
        list: List of tuples (title, avg_rating, type, review_count)
    """
    cached = get_cached("top_rated")
    if cached:
        return cached
    
    conn = get_connection()
    cur = conn.cursor()
    
    cur.execute("""
        SELECT 
            m.title, 
            ROUND(AVG(r.rating), 2) as avg_rating,
            m.type,
            COUNT(r.id) as review_count
        FROM media m
        JOIN reviews r ON m.id = r.media_id
        GROUP BY m.id
        HAVING COUNT(r.id) >= 1
        ORDER BY avg_rating DESC, review_count DESC
        LIMIT ?
    """, (limit,))
    
    result = cur.fetchall()
    conn.close()
    
    set_cached("top_rated", result, expiration=60)
    return result


def get_recommendations(user_id):
    """
    Get recommendations for a user based on their review history.
    
    Args:
        user_id (int): User ID
        
    Returns:
        list: List of recommended media
    """
    cache_key = f"recommendations_{user_id}"
    cached = get_cached(cache_key)
    if cached:
        return cached
    
    conn = get_connection()
    cur = conn.cursor()
    
    # Get user's reviewed media types
    cur.execute("""
        SELECT DISTINCT m.type 
        FROM reviews r
        JOIN media m ON r.media_id = m.id
        WHERE r.user_id = ?
    """, (user_id,))
    
    user_types = [row[0] for row in cur.fetchall()]
    
    if not user_types:
        # If user has no reviews, return top-rated media
        recommendations = get_top_rated(limit=5)
    else:
        # Get top-rated media in user's preferred types
        placeholders = ','.join(['?'] * len(user_types))
        cur.execute(f"""
            SELECT 
                m.id,
                m.title,
                m.type,
                ROUND(AVG(r.rating), 2) as avg_rating,
                COUNT(r.id) as review_count
            FROM media m
            JOIN reviews r ON m.id = r.media_id
            WHERE m.type IN ({placeholders})
            AND m.id NOT IN (
                SELECT media_id FROM reviews WHERE user_id = ?
            )
            GROUP BY m.id
            ORDER BY avg_rating DESC, review_count DESC
            LIMIT 5
        """, user_types + [user_id])
        
        recommendations = cur.fetchall()
    
    conn.close()
    
    set_cached(cache_key, recommendations, expiration=120)
    return recommendations
