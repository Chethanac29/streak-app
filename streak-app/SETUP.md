# Streak Tracker - Setup & Deployment Guide

## 🚀 Quick Start (5-10 mins)

### Option 1: Using Docker (Recommended for beginners)

```bash
# 1. Navigate to the project folder
cd streak-app

# 2. Start everything with Docker
docker-compose up

# 3. Visit in your browser
# Frontend: http://localhost:3000
# Backend: http://localhost:5000
```

That's it! Docker handles PostgreSQL, Flask, and React automatically.

---

### Option 2: Manual Setup (More Control)

#### Step 1: Backend Setup

```bash
cd backend

# Create Python virtual environment
python -m venv venv

# Activate it
# Windows PowerShell:
.\venv\Scripts\Activate.ps1
# Windows cmd:
venv\Scripts\activate.bat
# Mac/Linux:
source venv/bin/activate

# Install Python packages
pip install -r requirements.txt

# Create .env file
copy .env.example .env

# Edit .env and update DATABASE_URL (see below for PostgreSQL setup)
```

**PostgreSQL Setup:**

```bash
# If you have PostgreSQL installed locally:
createdb streak_db

# For Windows with psql:
psql -U postgres -c "CREATE DATABASE streak_db;"
```

If you don't have PostgreSQL:
1. Install from: https://www.postgresql.org/download/
2. Remember username/password during installation
3. Create database as shown above

**Run Backend:**

```bash
# Make sure you're in backend/ folder with venv activated
flask run

# Should see: "Running on http://127.0.0.1:5000"
```

#### Step 2: Frontend Setup (New Terminal/Tab)

```bash
cd frontend

# Install Node.js packages
npm install

# Start dev server
npm run dev

# Should see: "Local: http://localhost:3000"
```

#### Step 3: Test the App

1. Open `http://localhost:3000` in browser
2. Click "Register" and create account
3. Or login with: `test@example.com` / `password`
4. Create a task and mark it complete
5. Streak should increment!

---

## 📋 Detailed Setup Instructions

### Prerequisites Checklist

#### For Option 1 (Docker):
- [ ] Docker installed (https://www.docker.com/products/docker-desktop)
- [ ] Running on Windows/Mac/Linux

#### For Option 2 (Manual):

**Python Requirements:**
- [ ] Python 3.9+ (check: `python --version`)
- [ ] pip (check: `pip --version`)

**Node.js Requirements:**
- [ ] Node.js 16+ (check: `node --version`)
- [ ] npm (check: `npm --version`)
  - Get from: https://nodejs.org/

**Database Requirements:**
- [ ] PostgreSQL 12+ installed
  - Windows: https://www.postgresql.org/download/windows/
  - Mac: `brew install postgresql`
  - Linux: `sudo apt-get install postgresql`

### Database Setup (for Manual Option 2)

#### Windows (PowerShell):
```powershell
# Connect to PostgreSQL
psql -U postgres

# In psql prompt:
CREATE DATABASE streak_db;
\q
```

#### Mac/Linux:
```bash
# Create database
createdb streak_db

# Verify
psql -l | grep streak_db
```

### Backend Detailed Setup

1. **Navigate to backend:**
   ```bash
   cd streak-app/backend
   ```

2. **Create virtual environment:**
   ```bash
   python -m venv venv
   ```

3. **Activate virtual environment:**

   **Windows (PowerShell):**
   ```powershell
   .\venv\Scripts\Activate.ps1
   ```

   **Windows (Command Prompt):**
   ```cmd
   venv\Scripts\activate.bat
   ```

   **Mac/Linux:**
   ```bash
   source venv/bin/activate
   ```

   You should see `(venv)` in your terminal prompt when activated.

4. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

5. **Create .env file:**
   ```bash
   # Copy example
   cp .env.example .env
   # or on Windows:
   copy .env.example .env
   ```

6. **Edit .env with your settings:**

   ```env
   # For local PostgreSQL:
   DATABASE_URL=postgresql://postgres:postgres@localhost:5432/streak_db

   # For demo purposes:
   JWT_SECRET_KEY=demo-secret-key-change-in-production

   FLASK_ENV=development
   FLASK_APP=app.py
   ```

7. **Run Flask server:**
   ```bash
   flask run
   ```

   Expected output:
   ```
   WARNING in app.run_simple (running on 127.0.0.1:5000)
    * Serving Flask app 'app'
    * Debug mode: on
    * Running on http://127.0.0.1:5000
   ```

### Frontend Detailed Setup

1. **Navigate to frontend (in new terminal):**
   ```bash
   cd streak-app/frontend
   ```

2. **Install Node.js dependencies:**
   ```bash
   npm install
   ```

   This creates `node_modules/` folder (~300MB).

3. **Start development server:**
   ```bash
   npm run dev
   ```

   Expected output:
   ```
   VITE v5.0.0 ready in 234 ms

   ➜  Local:   http://localhost:3000/
   ➜  press h to show help
   ```

4. **Open in browser:**
   - Visit http://localhost:3000

### First-Time User Flow

1. **Register New Account:**
   - Username: `testuser`
   - Email: `test@example.com`
   - Password: `password123`
   - Click "Create Account"

2. **Create Your First Task:**
   - Click blue "+ Add Task" button
   - Name: "Morning Exercise"
   - Category: "Fitness"
   - Color: Pick your favorite
   - Click "Create Task"

3. **Mark Task Complete:**
   - Click "Mark Complete" on your task
   - Button turns green "Completed Today"
   - Current streak becomes 1

4. **Repeat Tomorrow:**
   - Come back next day
   - Click "Mark Complete" again
   - Streak increments to 2

5. **Earn Badges:**
   - Complete for 7 days = 🔥 "7-Day Streak" badge
   - Complete for 30 days = ⭐ "30-Day Streak" badge
   - Badges appear in "Achievements" section

---

## 🔧 Environment Variables

### Backend (.env)

```env
# Database connection (local PostgreSQL)
DATABASE_URL=postgresql://postgres:postgres@localhost:5432/streak_db

# JWT secret key (change in production!)
JWT_SECRET_KEY=your-super-secret-key-here

# Flask environment
FLASK_ENV=development

# Flask app
FLASK_APP=app.py
```

### Frontend (.env.local)

Frontend automatically connects to `localhost:5000` for API calls. If you need custom settings, create `.env.local` in frontend folder:

```
VITE_API_URL=http://localhost:5000
```

---

## 🐳 Docker Deployment

### Using Docker Compose (All-in-One)

```bash
cd streak-app
docker-compose up
```

This starts:
- **PostgreSQL** on `localhost:5432`
- **Flask Backend** on `localhost:5000`
- **React Frontend** on `localhost:3000`

### Stopping Docker:
```bash
docker-compose down
```

### View Logs:
```bash
docker-compose logs -f

# Just backend:
docker-compose logs -f backend

# Just frontend:
docker-compose logs -f frontend
```

---

## ✅ Testing the Installation

### Test Backend API

Open a terminal and test with curl:

```bash
# Health check
curl http://localhost:5000/api/health

# Should return:
# {"status":"healthy"}

# Register
curl -X POST http://localhost:5000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{"username":"test","email":"test@test.com","password":"pass"}'

# Should return user data and access_token
```

### Test Frontend

1. Open http://localhost:3000 in browser
2. You should see login screen
3. Click "Register" link
4. Fill in form and register
5. Should redirect to dashboard
6. Try creating a task

### Test Dark Mode

- Click moon icon in top-right
- Page should turn dark
- Reload page - dark mode persists

### Test Mobile Responsive

- Open DevTools: F12 or right-click → Inspect
- Click device icon (toggle device toolbar)
- Select iPhone X or similar
- App should be fully responsive

---

## 🐛 Troubleshooting

### Backend Won't Start

**Error: "Connection refused" / "Cannot connect to database"**
```bash
# 1. Check PostgreSQL is running
# Windows: Services → Search "postgres" → should be running
# Mac: brew services list
# Linux: sudo service postgresql status

# 2. Verify database exists
createdb streak_db
# or
psql -l | grep streak_db

# 3. Check .env DATABASE_URL is correct
cat .env

# 4. Try running with different URL
DATABASE_URL="postgresql://postgres:postgres@127.0.0.1:5432/streak_db" flask run
```

**Error: "Port 5000 already in use"**
```bash
# Find process using port 5000:
# Windows:
netstat -ano | findstr :5000
taskkill /PID <PID> /F

# Mac/Linux:
lsof -ti:5000 | xargs kill -9

# Or change port:
flask run --port 5001
```

**Error: "ModuleNotFoundError: No module named 'flask'"**
```bash
# Activate venv first
.\venv\Scripts\Activate.ps1
# Then reinstall
pip install -r requirements.txt
```

### Frontend Won't Start

**Error: "Port 3000 already in use"**
```bash
# Change port:
npm run dev -- --port 3001
```

**Error: "npm: command not found"**
```bash
# Install Node.js from:
https://nodejs.org/

# Verify installation:
node --version
npm --version
```

**Error: Dependencies won't install**
```bash
# Clear cache and reinstall:
rm -rf node_modules package-lock.json
npm install
```

### API Connection Errors

**Error: "Failed to fetch" / "ERR_CONNECTION_REFUSED"**
1. Ensure backend is running on `localhost:5000`
2. Check Flask output - should show "Running on..."
3. Test: `curl http://localhost:5000/api/health`
4. Check browser console (F12 → Console tab) for actual error

**Error: "401 Unauthorized" / "Invalid token"**
1. Clear browser localStorage: F12 → Application → Storage → Clear all
2. Logout and login again
3. Register new account

### Database Issues

**Error: "password authentication failed"**
```bash
# Wrong PostgreSQL password
# Check your .env DATABASE_URL

# On Windows, default is usually:
DATABASE_URL=postgresql://postgres:postgres@localhost:5432/streak_db

# Reset PostgreSQL password (Mac):
brew services stop postgresql
brew services start postgresql
```

**Error: "database doesn't exist"**
```bash
# Create database:
createdb streak_db

# Verify:
psql streak_db -c "SELECT 1"
```

---

## 📦 Useful Commands

### Backend

```bash
# Activate venv
.\venv\Scripts\Activate.ps1

# Deactivate venv
deactivate

# Reinstall dependencies
pip install -r requirements.txt --force-reinstall

# List installed packages
pip list

# Update requirements.txt
pip freeze > requirements.txt
```

### Frontend

```bash
# Install specific package
npm install axios

# Remove package
npm uninstall axios

# Check for updates
npm outdated

# Clear cache
npm cache clean --force

# Do full clean install
rm -rf node_modules package-lock.json && npm install
```

### Database

```bash
# Connect to database
psql streak_db

# List tables
\dt

# Exit psql
\q

# Backup database
pg_dump streak_db > backup.sql

# Restore database
psql streak_db < backup.sql
```

---

## 🚀 Production Deployment

### Heroku (Example)

```bash
# Install Heroku CLI
brew install heroku

# Login
heroku login

# Create app
heroku create your-streak-app

# Set environment variables
heroku config:set DATABASE_URL=...
heroku config:set JWT_SECRET_KEY=...

# Deploy
git push heroku main
```

### Vercel (Frontend)

```bash
# Install Vercel CLI
npm install -g vercel

# Deploy
cd frontend
vercel
```

---

## 📚 Helpful Resources

- **Flask Docs**: https://flask.palletsprojects.com/
- **SQLAlchemy Docs**: https://docs.sqlalchemy.org/
- **React Docs**: https://react.dev/
- **Tailwind CSS**: https://tailwindcss.com/docs
- **PostgreSQL Docs**: https://www.postgresql.org/docs/

---

## 🎉 You're All Set!

You now have a fully functional Streak Tracker app running locally. 

**Next steps:**
1. Play around with creating tasks
2. Mark completions for 7 days to earn badges
3. Try dark mode and responsive design
4. Check out the code in `backend/` and `frontend/` folders
5. Customize colors, badges, and features

**Have fun building streaks! 🔥**
