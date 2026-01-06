"""
Core review service with multithreading support.
"""

from database import get_connection
from observer import ReviewSubject, UserObserver
from cache import get_cached, set_cached, clear_cache
import threading
import sqlite3

# Global review subject for notifications
review_subject = ReviewSubject()

# Thread lock for concurrent review submissions
lock = threading.Lock()


def add_user(name):
    """
    Add a new user to the system.
    
    Args:
        name (str): User name (must be unique)
        
    Returns:
        int: User ID
        
    Raises:
        ValueError: If username already exists
    """
    conn = get_connection()
    cur = conn.cursor()
    
    try:
        # Check if user already exists
        cur.execute("SELECT id FROM users WHERE name = ?", (name,))
        existing = cur.fetchone()
        if existing:
            raise ValueError(f"Username '{name}' already exists. Please choose a different username.")
        
        cur.execute("INSERT INTO users (name) VALUES (?)", (name,))
        conn.commit()
        user_id = cur.lastrowid
    except sqlite3.IntegrityError:
        conn.rollback()
        raise ValueError(f"Username '{name}' already exists. Please choose a different username.")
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
    Notifies users who have favorited this media.
    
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
            
            # Get media title for notification
            cur.execute("SELECT title FROM media WHERE id = ?", (media_id,))
            media_result = cur.fetchone()
            media_title = media_result[0] if media_result else f"Media ID {media_id}"
            
        except Exception as e:
            conn.rollback()
            raise e
        finally:
            conn.close()
    
    # Notify users who have favorited this media (outside lock to avoid blocking)
    notify_favorite_users(media_id, media_title, rating)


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
        list: List of recommended media tuples (id, title, type, avg_rating, review_count)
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
    
    recommendations = []
    
    if not user_types:
        # If user has no reviews, return top-rated media with reviews
        # Convert format from (title, avg_rating, type, review_count) to (id, title, type, avg_rating, review_count)
        top_rated = get_top_rated(limit=5)
        for title, avg_rating, media_type, review_count in top_rated:
            # Get media ID
            cur.execute("SELECT id FROM media WHERE title = ? AND type = ?", (title, media_type))
            result = cur.fetchone()
            if result:
                media_id = result[0]
                recommendations.append((media_id, title, media_type, avg_rating, review_count))
    else:
        # Get top-rated media in user's preferred types that user hasn't reviewed
        placeholders = ','.join(['?'] * len(user_types))
        
        # First, try to get media with reviews that user hasn't reviewed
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
        
        # If not enough recommendations, add unreviewed media of preferred types
        if len(recommendations) < 5:
            reviewed_media_ids = [r[0] for r in recommendations]
            reviewed_media_ids_str = ','.join([str(mid) for mid in reviewed_media_ids]) if reviewed_media_ids else '0'
            
            cur.execute(f"""
                SELECT 
                    m.id,
                    m.title,
                    m.type,
                    COALESCE(ROUND(AVG(r.rating), 2), 0.0) as avg_rating,
                    COUNT(r.id) as review_count
                FROM media m
                LEFT JOIN reviews r ON m.id = r.media_id
                WHERE m.type IN ({placeholders})
                AND m.id NOT IN (
                    SELECT media_id FROM reviews WHERE user_id = ?
                )
                AND m.id NOT IN ({reviewed_media_ids_str})
                GROUP BY m.id
                ORDER BY avg_rating DESC, review_count DESC, m.title
                LIMIT ?
            """, user_types + [user_id] + [5 - len(recommendations)])
            
            additional = cur.fetchall()
            recommendations.extend(additional)
        
        # If still no recommendations, fall back to top-rated media
        if not recommendations:
            top_rated = get_top_rated(limit=5)
            for title, avg_rating, media_type, review_count in top_rated:
                cur.execute("SELECT id FROM media WHERE title = ? AND type = ?", (title, media_type))
                result = cur.fetchone()
                if result:
                    media_id = result[0]
                    # Check if user hasn't reviewed this media
                    cur.execute("SELECT COUNT(*) FROM reviews WHERE user_id = ? AND media_id = ?", (user_id, media_id))
                    if cur.fetchone()[0] == 0:
                        recommendations.append((media_id, title, media_type, avg_rating, review_count))
    
    conn.close()
    
    # Limit to 5 recommendations
    recommendations = recommendations[:5]
    
    set_cached(cache_key, recommendations, expiration=120)
    return recommendations


def add_media(title, media_type):
    """
    Add a new media item to the database using Factory Pattern.
    
    Args:
        title (str): Media title
        media_type (str): Media type (movie, webshow, song)
        
    Returns:
        int: Media ID
    """
    from factory import MediaFactory
    
    # Validate and create media using Factory Pattern
    media = MediaFactory.create_media(media_type, title)
    
    conn = get_connection()
    cur = conn.cursor()
    
    try:
        cur.execute(
            "INSERT INTO media (title, type) VALUES (?, ?)",
            (title, media.type)
        )
        conn.commit()
        media_id = cur.lastrowid
        
        # Clear relevant caches
        clear_cache("top_rated")
        
    except Exception as e:
        conn.rollback()
        raise e
    finally:
        conn.close()
    
    return media_id


def add_favorite(user_id, media_id):
    """
    Add a media item to user's favorites.
    
    Args:
        user_id (int): User ID
        media_id (int): Media ID
        
    Returns:
        bool: True if added, False if already exists
    """
    conn = get_connection()
    cur = conn.cursor()
    
    try:
        cur.execute(
            "INSERT INTO favorites (user_id, media_id) VALUES (?, ?)",
            (user_id, media_id)
        )
        conn.commit()
        return True
    except sqlite3.IntegrityError:
        # Already favorited
        return False
    except Exception as e:
        conn.rollback()
        raise e
    finally:
        conn.close()


def get_user_favorites(user_id):
    """
    Get all favorite media for a user.
    
    Args:
        user_id (int): User ID
        
    Returns:
        list: List of tuples (media_id, title, type)
    """
    conn = get_connection()
    cur = conn.cursor()
    
    cur.execute("""
        SELECT m.id, m.title, m.type
        FROM favorites f
        JOIN media m ON f.media_id = m.id
        WHERE f.user_id = ?
        ORDER BY f.created_at DESC
    """, (user_id,))
    
    result = cur.fetchall()
    conn.close()
    return result


def get_users_who_favorited(media_id):
    """
    Get all users who have favorited a specific media.
    
    Args:
        media_id (int): Media ID
        
    Returns:
        list: List of tuples (user_id, username)
    """
    conn = get_connection()
    cur = conn.cursor()
    
    cur.execute("""
        SELECT u.id, u.name
        FROM favorites f
        JOIN users u ON f.user_id = u.id
        WHERE f.media_id = ?
    """, (media_id,))
    
    result = cur.fetchall()
    conn.close()
    return result


def notify_favorite_users(media_id, media_title, rating):
    """
    Notify all users who have favorited this media about the new review.
    Uses Observer Pattern to send notifications.
    
    Args:
        media_id (int): Media ID
        media_title (str): Media title
        rating (int): Rating given
    """
    # Get users who favorited this media
    favorite_users = get_users_who_favorited(media_id)
    
    if not favorite_users:
        return
    
    # Create temporary observers for each user and notify them
    temp_observers = []
    for user_id, username in favorite_users:
        observer = UserObserver(username)
        review_subject.subscribe(observer)
        temp_observers.append(observer)
    
    # Notify all subscribed observers
    message = f"New review added for '{media_title}' (Rating: {rating}/5)"
    review_subject.notify(message)
    
    # Unsubscribe temporary observers after notification
    for observer in temp_observers:
        review_subject.unsubscribe(observer)
