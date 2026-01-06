"""Quick test to verify recommendations only return media with ratings."""

from review_service import get_recommendations
from cache import clear_cache

# Clear cache
clear_cache()

print("Testing recommendations for all users:")
print("=" * 60)

for user_id in [1, 2, 3]:
    recommendations = get_recommendations(user_id)
    if recommendations:
        all_have_reviews = all(r[4] > 0 for r in recommendations)
        print(f"\nUser {user_id}:")
        print(f"  Recommendations: {len(recommendations)}")
        print(f"  All have reviews: {all_have_reviews}")
        for rec in recommendations:
            media_id, title, media_type, avg_rating, review_count = rec
            print(f"    - {title} ({media_type}): {avg_rating}/5, {review_count} reviews")
    else:
        print(f"\nUser {user_id}: No recommendations")

print("\n" + "=" * 60)
print("Test complete!")
