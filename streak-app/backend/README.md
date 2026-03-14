# Streak Tracker - Backend

A Python Flask REST API for tracking daily habits and maintaining streaks.

## Features

- User authentication with JWT
- Create and manage multiple tasks
- Track daily completions with streak calculation
- Automatic badge awarding system
- Complete REST API with CORS support
- PostgreSQL database with SQLAlchemy ORM

## Setup

### Prerequisites
- Python 3.9+
- PostgreSQL 12+
- pip

### Installation

```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Create .env file
cp .env.example .env

# Update .env with your settings
DATABASE_URL=postgresql://user:password@localhost:5432/streak_db
JWT_SECRET_KEY=your-secret-key-change-in-production
FLASK_ENV=development
```

### Database Setup

```bash
# Create PostgreSQL database
createdb streak_db

# The Flask app will create tables automatically on first run
```

### Running the Server

```bash
flask run
# Server runs at http://localhost:5000
```

## Project Structure

```
backend/
  app.py              # Flask app factory and configuration
  models.py           # SQLAlchemy ORM models
  config.py           # App configuration
  requirements.txt    # Python dependencies
  .env.example        # Environment variables template
  routes/
    auth.py           # Authentication endpoints
    tasks.py          # Task CRUD and completion endpoints
  utils/
    streak_calc.py    # Streak calculation logic
    badges.py         # Badge awarding logic
```

## API Documentation

### Authentication

#### Register
```
POST /api/auth/register
Content-Type: application/json

{
  "username": "john",
  "email": "john@example.com",
  "password": "password123"
}

Response: {
  "user": { "id": 1, "username": "john", "email": "john@example.com", ... },
  "access_token": "eyJhbGc..."
}
```

#### Login
```
POST /api/auth/login
Content-Type: application/json

{
  "email": "john@example.com",
  "password": "password123"
}

Response: {
  "user": { ... },
  "access_token": "eyJhbGc..."
}
```

### Tasks

#### Get All Tasks
```
GET /api/tasks
Authorization: Bearer {token}

Response: [
  {
    "id": 1,
    "name": "Exercise",
    "category": "fitness",
    "current_streak": 5,
    "longest_streak": 12,
    "total_completions": 20,
    "completed_today": true,
    ...
  },
  ...
]
```

#### Create Task
```
POST /api/tasks
Authorization: Bearer {token}
Content-Type: application/json

{
  "name": "Meditate",
  "description": "10 minute daily meditation",
  "category": "health",
  "color": "#10B981"
}

Response: { "id": 2, "name": "Meditate", ... }
```

#### Complete Task
```
POST /api/tasks/{task_id}/complete
Authorization: Bearer {token}

Response: {
  "message": "Task completed",
  "current_streak": 6,
  "completed_today": true
}
```

#### Get Task Stats
```
GET /api/tasks/{task_id}/stats
Authorization: Bearer {token}

Response: {
  "task_id": 1,
  "current_streak": 5,
  "longest_streak": 12,
  "total_completions": 20,
  "completed_today": true
}
```

## Database Schema

### Users
| Field | Type | Notes |
|-------|------|-------|
| id | Integer | Primary key |
| username | String | Unique, indexed |
| email | String | Unique, indexed |
| password_hash | String | Hashed with Werkzeug |
| created_at | DateTime | Default: now |

### Tasks
| Field | Type | Notes |
|-------|------|-------|
| id | Integer | Primary key |
| user_id | Integer | Foreign key to users |
| name | String | Task name |
| description | Text | Optional |
| category | String | Default: "general" |
| color | String | Hex color, default: "#3B82F6" |
| created_at | DateTime | Default: now |
| is_active | Boolean | Default: True |

### Completions
| Field | Type | Notes |
|-------|------|-------|
| id | Integer | Primary key |
| task_id | Integer | Foreign key to tasks, indexed |
| completed_date | Date | Unique with task_id |
| timestamp | DateTime | Default: now |

### Badges
| Field | Type | Notes |
|-------|------|-------|
| id | Integer | Primary key |
| name | String | Unique |
| description | Text | Optional |
| icon | String | Emoji or icon name |
| requirement_type | String | "streak", "total", or "tasks" |
| requirement_value | Integer | Threshold value |

## Streak Calculation

### Current Streak
Counts consecutive days backwards from today. Breaks if a day is skipped.

Example:
- Complete on: Day 8, 7, 6, 5 → Current streak = 4
- Complete on: Day 8, 7, 6, 4 → Current streak = 0 (breaks on day 5)

### Longest Streak
Tracks the best consecutive day streak ever achieved.

### One Completion Per Day
A task can only be marked complete once per calendar day. Attempts to complete again show a 409 Conflict error.

## Error Handling

All errors return standard JSON responses:

```json
{
  "error": "Error message"
}
```

Common status codes:
- 200: Success
- 201: Created
- 400: Bad Request
- 401: Unauthorized
- 404: Not Found
- 409: Conflict
- 500: Server Error

## Badge System

Default badges initialized automatically:

| Badge | Icon | Requirement |
|-------|------|-------------|
| 7-Day Streak | 🔥 | 7 consecutive days |
| 30-Day Streak | ⭐ | 30 consecutive days |
| 100-Day Streak | 👑 | 100 consecutive days |
| Century Club | 💯 | 100 total completions |
| Task Master | 🎯 | 5 active tasks |

Badges are automatically awarded when criteria are met.

## Environment Variables

```
DATABASE_URL=postgresql://user:password@localhost:5432/streak_db
JWT_SECRET_KEY=your-secret-key
FLASK_ENV=development
FLASK_APP=app.py
```

## Development

### Running Tests
```bash
# Create test database
createdb streak_db_test

# Run tests
pytest
```

### Database Migrations (with Alembic)
```bash
# Init migrations
flask db init

# Create migration
flask db migrate -m "Description"

# Apply migration
flask db upgrade
```

## Production Deployment

1. Update `.env` with production settings
2. Set `FLASK_ENV=production`
3. Use a production WSGI server (Gunicorn, uWSGI)
4. Enable HTTPS
5. Use environment variables for secrets

Example with Gunicorn:
```bash
gunicorn -w 4 -b 0.0.0.0:5000 app:create_app()
```

## Troubleshooting

- **Port 5000 in use**: `lsof -ti:5000 | xargs kill -9`
- **Database connection error**: Verify PostgreSQL is running and DATABASE_URL is correct
- **JWT errors**: Ensure JWT_SECRET_KEY is set in .env
- **CORS errors**: Frontend must be whitelisted in Flask CORS config

## Dependencies

- Flask 2.3.3
- Flask-SQLAlchemy 3.0.5
- Flask-CORS 4.0.0
- Flask-JWT-Extended 4.5.2
- psycopg2-binary 2.9.7
- Werkzeug 2.3.7

## License
MIT
