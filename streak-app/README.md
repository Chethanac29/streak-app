# Streak Tracker App

A full-stack web application to track and maintain daily habit streaks with an Apple-inspired clean UI.

## Features

### Core Features
✅ Create and manage multiple tasks  
✅ Mark daily completions with one-click  
✅ Automatic streak calculation (consecutive days)  
✅ Track longest streak and total completions  
✅ Earn badges on streak milestones (7-day, 30-day, etc.)  
✅ Organize tasks with categories and colors  
✅ Dark mode & responsive design  

### Tech Stack

**Frontend:**
- React 18 + Vite
- Tailwind CSS (Apple-inspired design)
- Lucide React (icons)
- Zustand (state management)
- React Router (navigation)
- Axios (HTTP client)

**Backend:**
- Python Flask
- SQLAlchemy ORM
- PostgreSQL (relational database)
- Flask-JWT-Extended (authentication)
- Flask-CORS (API access)

## Project Structure

```
streak-app/
├── backend/
│   ├── app.py                 # Flask app factory
│   ├── models.py              # SQLAlchemy ORM models
│   ├── config.py              # Configuration
│   ├── requirements.txt        # Python dependencies
│   ├── .env.example            # Environment variables example
│   ├── routes/
│   │   ├── auth.py            # Authentication endpoints
│   │   └── tasks.py           # Task management endpoints
│   └── utils/
│       ├── streak_calc.py     # Streak calculation logic
│       └── badges.py          # Badge awarding logic
│
└── frontend/
    ├── src/
    │   ├── components/        # Reusable UI components
    │   ├── pages/             # Page components
    │   ├── services/          # API service calls
    │   ├── store/             # Zustand stores
    │   ├── hooks/             # Custom React hooks
    │   ├── App.jsx            # App component with routing
    │   ├── main.jsx           # Entry point
    │   └── index.css          # Tailwind styles
    ├── package.json
    ├── vite.config.js
    ├── tailwind.config.js
    └── index.html
```

## Quick Start

### Prerequisites
- Node.js 16+ and npm
- Python 3.9+
- PostgreSQL 12+

### Setup Instructions

#### 1. Backend Setup

```bash
cd backend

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

# Update .env with your PostgreSQL connection string
# DATABASE_URL=postgresql://user:password@localhost:5432/streak_db

# Run migrations (if using Alembic)
# flask db upgrade

# Start the backend server
flask run
# Server runs at http://localhost:5000
```

#### 2. Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Start development server
npm run dev
# App runs at http://localhost:3000
```

#### 3. Database Setup (PostgreSQL)

```bash
# Create database
createdb streak_db

# User will be created automatically by Flask on first run
```

### Using Docker (Optional)

```bash
docker-compose up
```

This will start:
- Flask backend on `localhost:5000`
- React frontend on `localhost:3000`
- PostgreSQL database on `localhost:5432`

## API Endpoints

### Authentication
- `POST /api/auth/register` - Register new user
- `POST /api/auth/login` - Login user
- `GET /api/auth/me` - Get current user (requires JWT)
- `POST /api/auth/refresh` - Refresh access token

### Tasks
- `GET /api/tasks` - Get all tasks
- `GET /api/tasks/<id>` - Get specific task
- `POST /api/tasks` - Create new task
- `PUT /api/tasks/<id>` - Update task
- `DELETE /api/tasks/<id>` - Delete task
- `POST /api/tasks/<id>/complete` - Mark task complete for today
- `GET /api/tasks/<id>/stats` - Get task statistics
- `GET /api/tasks/completions/<id>` - Get completion history

## Database Schema

### Users
- id (PK)
- username (unique)
- email (unique)
- password_hash
- created_at

### Tasks
- id (PK)
- user_id (FK)
- name
- description
- category
- color
- created_at
- is_active

### Completions
- id (PK)
- task_id (FK)
- completed_date (unique with task_id)
- timestamp

### Badges
- id (PK)
- name
- description
- icon
- requirement_type ('streak', 'total', 'tasks')
- requirement_value

### User Badges (M2M)
- user_id (FK, PK)
- badge_id (FK, PK)
- earned_at

## Features Explained

### Streak Calculation
- **Current Streak**: Counts consecutive days with at least one completion. Resets if a day is skipped.
- **Longest Streak**: Tracks the best consecutive day streak ever achieved.
- **One Completion Per Day**: Prevents gaming the system. A task can only count once per calendar day.

### Badges
Automatic badges awarded on milestones:
- 🔥 7-Day Streak: Complete a task for 7 consecutive days
- ⭐ 30-Day Streak: Complete a task for 30 consecutive days
- 👑 100-Day Streak: Complete a task for 100 consecutive days
- 💯 Century Club: Reach 100 total completions
- 🎯 Task Master: Create and maintain 5 different tasks

### Dark Mode
- Toggle dark mode in top-right corner
- Persists to localStorage
- Fully themed with Tailwind CSS

## Testing

### Test User Credentials
- Email: `test@example.com`
- Password: `password`

### Manual Testing Flow
1. Register new account or login with test credentials
2. Create a task with a name and category
3. Click "Mark Complete" to complete task for today
4. Streak should increment to 1
5. Complete for 7 consecutive days to earn "7-Day Streak" badge
6. Toggle dark mode and verify styling
7. Test on mobile (375px width)

## Development

### Frontend Development
```bash
cd frontend
npm run dev        # Start dev server
npm run build      # Build for production
npm run preview    # Preview production build
```

### Backend Development
```bash
cd backend
flask run          # Start dev server
# Edit models.py, routes/, utils/ and restart
```

## Troubleshooting

### Backend Issues
- **PostgreSQL connection error**: Verify DATABASE_URL in .env
- **Port 5000 in use**: Change port in app.py or kill process
- **Models not syncing**: Delete and recreate database

### Frontend Issues
- **API not responding**: Ensure backend is running on :5000
- **CSS not loading**: Clear browser cache and rebuild
- **Dark mode not working**: Check localStorage permissions

## Future Enhancements
- Calendar heatmap visualization
- Notifications/reminders
- Social features (leaderboards, sharing)
- Data export (CSV, JSON)
- Advanced analytics and charts
- Offline mode with sync

## License
MIT

## Contributing
Pull requests welcome! Please follow the code style and add tests for new features.

---

**Questions or issues? Check the individual README files in backend/ and frontend/ directories.**
