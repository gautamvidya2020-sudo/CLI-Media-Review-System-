# Phase Verification Guide

This document helps verify that each phase's objectives are met and can be easily rolled back if needed.

## Git Commits Overview

Each phase is committed separately for easy rollback:

```
acb2876 Fix: Removed emojis for Windows compatibility and fixed --h argument parsing
8ab814f Phase 7: Documentation and Dependencies
0ed5100 Phase 6: CLI Interface
600718a Phase 5: Core Review Logic + Multithreading
bc0504a Phase 4: Redis Caching
975e84c Phase 3: Observer Pattern
b66ef9a Phase 2: Factory Pattern
302ffd1 Phase 1: Database Design
```

## How to Rollback

To rollback to a specific phase:
```bash
git reset --hard <commit-hash>
```

Example: Rollback to Phase 5
```bash
git reset --hard 600718a
```

## Phase Verification

### Phase 1: Database Design ✅
**Objective**: SQLite database with users, media, and reviews tables

**Verification**:
```bash
python -c "from database import init_db, get_connection; init_db(); conn = get_connection(); cur = conn.cursor(); cur.execute('SELECT name FROM sqlite_master WHERE type=\"table\"'); print(cur.fetchall())"
```

**Expected Output**: `[('users',), ('media',), ('reviews',)]`

**Files**: `database.py`

---

### Phase 2: Factory Pattern ✅
**Objective**: Factory pattern for creating different media types

**Verification**:
```bash
python -c "from factory import MediaFactory; m1 = MediaFactory.create_media('movie', 'Test Movie'); m2 = MediaFactory.create_media('webshow', 'Test Show'); m3 = MediaFactory.create_media('song', 'Test Song'); print(f'{m1.type}, {m2.type}, {m3.type}')"
```

**Expected Output**: `movie, webshow, song`

**Files**: `models.py`, `factory.py`

---

### Phase 3: Observer Pattern ✅
**Objective**: Observer pattern for real-time notifications

**Verification**:
```bash
python -c "from observer import ReviewSubject, UserObserver; subject = ReviewSubject(); obs = UserObserver('TestUser'); subject.subscribe(obs); subject.notify('Test notification')"
```

**Expected Output**: `[Notification to TestUser] Test notification`

**Files**: `observer.py`

---

### Phase 4: Redis Caching ✅
**Objective**: Redis caching for fast data retrieval

**Verification**:
```bash
python -c "from cache import get_cached, set_cached; set_cached('test_key', {'test': 'data'}); print(get_cached('test_key'))"
```

**Expected Output**: `{'test': 'data'}` (or `None` if Redis is not running - system works without Redis)

**Files**: `cache.py`

**Note**: System works without Redis, but caching will be disabled.

---

### Phase 5: Core Review Logic + Multithreading ✅
**Objective**: Thread-safe review operations with concurrent submission support

**Verification**:
```bash
python -c "from review_service import add_review; import threading; threads = []; [threads.append(threading.Thread(target=add_review, args=(1, 1, 5, f'Review {i}'))) for i in range(3)]; [t.start() for t in threads]; [t.join() for t in threads]; print('All reviews added')"
```

**Expected Output**: `All reviews added` (without errors)

**Files**: `review_service.py`

---

### Phase 6: CLI Interface ✅
**Objective**: Complete CLI with all commands

**Verification**:
```bash
# Test all commands
python media_review.py --h
python media_review.py --list
python media_review.py --search "Dangal"
python media_review.py --review 1 5 "Great!"
python media_review.py --top-rated
python media_review.py --recommend 1
```

**Expected**: All commands execute without errors

**Files**: `media_review.py`

---

### Phase 7: Documentation ✅
**Objective**: Complete documentation and dependencies

**Verification**:
```bash
# Check files exist
ls requirements.txt README.md
cat requirements.txt
```

**Expected**: Files exist with proper content

**Files**: `requirements.txt`, `README.md`

---

## Testing Complete Workflow

1. **List all media**:
   ```bash
   python media_review.py --list
   ```

2. **Add reviews** (multithreading test):
   ```bash
   python media_review.py --review 1 5 "Excellent!"
   python media_review.py --review 2 4 "Good"
   python media_review.py --review 3 5 "Amazing"
   ```

3. **Search media**:
   ```bash
   python media_review.py --search "3 Idiots"
   ```

4. **Get top-rated**:
   ```bash
   python media_review.py --top-rated
   ```

5. **Get recommendations**:
   ```bash
   python media_review.py --recommend 1
   ```

6. **Show help**:
   ```bash
   python media_review.py --h
   ```

---

## Design Patterns Verification

### Factory Pattern
- ✅ `MediaFactory.create_media()` creates appropriate media types
- ✅ Easy to extend with new media types (just add to factory)

### Observer Pattern
- ✅ `ReviewSubject` notifies observers on new reviews
- ✅ `UserObserver` receives and displays notifications
- ✅ Can subscribe/unsubscribe observers dynamically

---

## Technologies Verification

- ✅ **SQLite**: Database file created (`media_review.db`)
- ✅ **Redis**: Optional caching (works without Redis)
- ✅ **Multithreading**: Thread-safe operations with locks
- ✅ **Git**: All phases committed separately
- ✅ **Python**: All modules importable and functional

---

## Known Limitations

1. **User Management**: Currently uses hardcoded `user_id=1` for reviews. Can be extended with user authentication.
2. **Redis**: Optional - system works without Redis but caching is disabled.
3. **Observer Notifications**: Notifications are printed to console. In production, could be sent via email/websocket.

---

## Rollback Examples

### Rollback to Phase 5 (before CLI)
```bash
git reset --hard 600718a
```

### Rollback to Phase 3 (before Redis)
```bash
git reset --hard 975e84c
```

### View changes in a phase
```bash
git show 600718a
```

### Compare two phases
```bash
git diff 302ffd1 600718a
```
