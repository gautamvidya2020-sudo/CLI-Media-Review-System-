
# Media Review System

A CLI-based Media Review System that allows users to review movies, web shows, and songs, store ratings, and retrieve recommendations.

## Technologies Used

- **Python** - Core development
- **SQLite** - Relational Database for data storage
- **Redis** - Caching frequently accessed reviews
- **Multithreading** - Handling multiple review submissions concurrently
- **Factory Pattern** - Managing different media types
- **Observer Pattern** - Real-time updates on new reviews
- **Git** - Version control and collaboration

## Features & Functionalities

- **User Management**: Add and track users reviewing media
- **Media Storage & Reviews**: Users can review and rate Movies, Web Shows, and Songs
- **Multithreading for Concurrent Submissions**: Ensures multiple users can submit reviews simultaneously
- **Redis Caching for Fast Data Retrieval**: Frequently accessed reviews are stored in memory
- **Factory Pattern for Media Types**: A structured approach to handling different media categories
- **Observer Pattern for Notifications**: Users get alerts when a new review is added for their favorite media
- **Git Version Control**: Maintain structured workflow using Git best practices

## Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd media_review_system
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Install and start Redis (optional, for caching):
   - **Windows**: Download from [Redis for Windows](https://github.com/microsoftarchive/redis/releases)
   - **Linux/Mac**: `sudo apt-get install redis-server` or `brew install redis`
   - Start Redis: `redis-server`

## Usage

### Available Commands

```bash
# View all media
python media_review.py --list

# Add a review
python media_review.py --review <media_id> <rating> <comment>
# Example: python media_review.py --review 1 5 "Great movie!"

# Search by title
python media_review.py --search <title>
# Example: python media_review.py --search "Dangal"

# Get top-rated media
python media_review.py --top-rated

# Get recommendations
python media_review.py --recommend <user_id>
# Example: python media_review.py --recommend 1

# Show help
python media_review.py --h
```

## Project Structure

```
media-review-system/
│
├── media_review.py        # CLI entry point
├── database.py            # SQLite DB handling
├── models.py              # Media + User models
├── factory.py             # Factory Pattern
├── observer.py            # Observer Pattern
├── cache.py               # Redis caching
├── review_service.py      # Core business logic
├── requirements.txt       # Python dependencies
└── README.md              # Project documentation
```

## Database Schema

### Users
- `id` (PK) - Primary key
- `name` - User name (unique)

### Media
- `id` (PK) - Primary key
- `title` - Media title
- `type` - Media type (movie/webshow/song)

### Reviews
- `id` (PK) - Primary key
- `user_id` (FK) - Foreign key to users
- `media_id` (FK) - Foreign key to media
- `rating` - Rating (1-5)
- `comment` - Review comment
- `timestamp` - Review timestamp

## Design Patterns

### Factory Pattern
The `MediaFactory` class creates different media types (Movie, WebShow, Song) based on the type parameter, making it easy to extend with new media types.

### Observer Pattern
The `ReviewSubject` class notifies subscribed observers when new reviews are added, enabling real-time notifications.

## Development

### Git Workflow

The project follows a structured Git workflow with separate branches for each feature:

```bash
# Feature branches
git checkout -b feature/factory-pattern
git checkout -b feature/redis-cache
git checkout -b feature/multithreading
```

### Commits

Each phase is committed separately for easy rollback:
- Phase 0: Project Setup
- Phase 1: Database Design
- Phase 2: Factory Pattern
- Phase 3: Observer Pattern
- Phase 4: Redis Caching
- Phase 5: Core Review Logic + Multithreading
- Phase 6: CLI Interface

## Notes

- Redis is optional. The system will work without Redis but caching will be disabled.
- The database file `media_review.db` will be created automatically on first run.
- Sample media data is inserted automatically if the database is empty.

## License

This project is for educational purposes.




