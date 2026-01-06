"""
CLI-based Media Review System
Main entry point for the application.
"""

import argparse
import sys
from database import init_db, insert_sample_media
from review_service import (
    add_review, get_all_media, search_media, 
    get_top_rated, get_recommendations, get_user_id
)
import threading


def print_help():
    """Print help message with all available commands."""
    help_text = """
Media Review System - CLI Commands
==================================

Available Commands:
-------------------
--list                    View all available media
--review <media_id> <rating> <comment>
                         Add a review for a media item
                         Example: --review 1 5 "Great movie!"
                         
--search <title>         Search media by title
                         Example: --search "3 Idiots"
                         
--top-rated              Get top-rated media
                         
--recommend <user_id>    Get personalized recommendations
                         Example: --recommend 1
                         
--h, --help              Show this help message

Examples:
---------
python media_review.py --list
python media_review.py --review 1 5 "Excellent movie!"
python media_review.py --search "Dangal"
python media_review.py --top-rated
python media_review.py --recommend 1
python media_review.py --h
"""
    print(help_text)


def main():
    """Main CLI entry point."""
    # Initialize database
    init_db()
    insert_sample_media()
    
    # Setup argument parser
    parser = argparse.ArgumentParser(
        description="Media Review System - Review movies, web shows, and songs",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        add_help=False
    )
    
    parser.add_argument(
        "--list",
        action="store_true",
        help="View all available media"
    )
    
    parser.add_argument(
        "--review",
        nargs=3,
        metavar=('MEDIA_ID', 'RATING', 'COMMENT'),
        help="Add a review: --review <media_id> <rating(1-5)> <comment>"
    )
    
    parser.add_argument(
        "--search",
        metavar="TITLE",
        help="Search media by title"
    )
    
    parser.add_argument(
        "--top-rated",
        action="store_true",
        help="Get top-rated media"
    )
    
    parser.add_argument(
        "--recommend",
        type=int,
        metavar="USER_ID",
        help="Get personalized recommendations for a user"
    )
    
    parser.add_argument(
        "--h",
        dest="help",
        action="store_true",
        help="Show help message"
    )
    
    parser.add_argument(
        "--help",
        dest="help",
        action="store_true",
        help="Show help message"
    )
    
    args = parser.parse_args()
    
    # Handle help command
    if args.help or len(sys.argv) == 1:
        print_help()
        return
    
    # Handle list command
    if args.list:
        media_list = get_all_media()
        if not media_list:
            print("\nNo media found in the database.")
        else:
            print("\nAvailable Media:")
            print("-" * 50)
            for media_id, title, media_type in media_list:
                print(f"  ID: {media_id:3d} | {title:30s} | Type: {media_type}")
            print()
    
    # Handle review command
    elif args.review:
        try:
            media_id, rating, comment = args.review
            media_id = int(media_id)
            rating = int(rating)
            
            if rating < 1 or rating > 5:
                print("Error: Rating must be between 1 and 5")
                return
            
            # For simplicity, using user_id=1 (can be extended)
            # In a real system, you'd get this from authentication
            user_id = 1
            
            # Add review in a separate thread for multithreading demo
            def review_thread():
                add_review(user_id, media_id, rating, comment)
                print(f"\n[SUCCESS] Review added successfully!")
                print(f"   Media ID: {media_id}")
                print(f"   Rating: {rating}/5")
                print(f"   Comment: {comment}\n")
            
            thread = threading.Thread(target=review_thread)
            thread.start()
            thread.join()
            
        except ValueError:
            print("Error: media_id and rating must be integers")
        except Exception as e:
            print(f"Error adding review: {e}")
    
    # Handle search command
    elif args.search:
        results = search_media(args.search)
        if not results:
            print(f"\n[SEARCH] No results found for '{args.search}'\n")
        else:
            print(f"\n[SEARCH] Search results for '{args.search}':")
            print("-" * 50)
            for media_id, title, media_type in results:
                print(f"  ID: {media_id:3d} | {title:30s} | Type: {media_type}")
            print()
    
    # Handle top-rated command
    elif args.top_rated:
        top_media = get_top_rated()
        if not top_media:
            print("\n[TOP-RATED] No rated media found.\n")
        else:
            print("\n[TOP-RATED] Top-Rated Media:")
            print("-" * 70)
            for title, avg_rating, media_type, review_count in top_media:
                print(f"  {title:30s} | Rating: {avg_rating:4.2f}/5 | "
                      f"Type: {media_type:10s} | Reviews: {review_count}")
            print()
    
    # Handle recommend command
    elif args.recommend:
        recommendations = get_recommendations(args.recommend)
        if not recommendations:
            print(f"\n[RECOMMENDATIONS] No recommendations found for user {args.recommend}\n")
        else:
            print(f"\n[RECOMMENDATIONS] Recommendations for User {args.recommend}:")
            print("-" * 70)
            if isinstance(recommendations[0], tuple) and len(recommendations[0]) == 5:
                # Format: (id, title, type, avg_rating, review_count)
                for media_id, title, media_type, avg_rating, review_count in recommendations:
                    print(f"  ID: {media_id:3d} | {title:30s} | "
                          f"Rating: {avg_rating:4.2f}/5 | Type: {media_type}")
            else:
                # Format: (title, avg_rating, type, review_count)
                for title, avg_rating, media_type, review_count in recommendations:
                    print(f"  {title:30s} | Rating: {avg_rating:4.2f}/5 | "
                          f"Type: {media_type:10s} | Reviews: {review_count}")
            print()
    
    else:
        print_help()


if __name__ == "__main__":
    main()
