# Streak Tracker - Frontend

A beautiful React app for tracking and maintaining daily streaks with a clean macOS-inspired UI.

## Features

- 🔥 Track multiple tasks and maintain streaks
- 📊 View completion statistics
- 🏆 Earn badges for achievements
- 🌙 Dark mode support
- 📱 Fully responsive design
- 🎨 Apple-inspired clean UI

## Setup

### Prerequisites
- Node.js 16+
- npm or yarn

### Installation

```bash
cd frontend
npm install
npm run dev
```

The app will be available at `http://localhost:3000`

## Project Structure

```
src/
  components/          # Reusable React components
  pages/              # Page components (Login, Register, Dashboard)
  services/           # API service calls
  store/              # Zustand stores (auth, tasks)
  hooks/              # Custom React hooks
  index.css           # Tailwind CSS styles
  main.jsx            # Entry point
  App.jsx             # Main app with routing
```

## API Configuration

Make sure the backend is running at `http://localhost:5000`

## Build

```bash
npm run build
npm run preview
```
