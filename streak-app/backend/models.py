from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime, date

db = SQLAlchemy()

# Association table for user-badge relationship
user_badges = db.Table(
    'user_badges',
    db.Column('user_id', db.Integer, db.ForeignKey('user.id'), primary_key=True),
    db.Column('badge_id', db.Integer, db.ForeignKey('badge.id'), primary_key=True),
    db.Column('earned_at', db.DateTime, default=datetime.utcnow)
)

class User(db.Model):
    """User model"""
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False, index=True)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(200), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    tasks = db.relationship('Task', backref='user', lazy=True, cascade='all, delete-orphan')
    badges = db.relationship('Badge', secondary=user_badges, backref='users')
    
    def set_password(self, password):
        """Hash and set password"""
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        """Check if password matches hash"""
        return check_password_hash(self.password_hash, password)
    
    def to_dict(self):
        return {
            'id': self.id,
            'username': self.username,
            'email': self.email,
            'created_at': self.created_at.isoformat()
        }

class Task(db.Model):
    """Task model"""
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False, index=True)
    name = db.Column(db.String(120), nullable=False)
    description = db.Column(db.Text, nullable=True)
    category = db.Column(db.String(50), default='general')
    color = db.Column(db.String(7), default='#3B82F6')  # Tailwind blue
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    is_active = db.Column(db.Boolean, default=True)
    
    # Relationships
    completions = db.relationship('Completion', backref='task', lazy=True, cascade='all, delete-orphan')
    
    def to_dict(self, current_streak=0, longest_streak=0):
        return {
            'id': self.id,
            'name': self.name,
            'description': self.description,
            'category': self.category,
            'color': self.color,
            'created_at': self.created_at.isoformat(),
            'is_active': self.is_active,
            'current_streak': current_streak,
            'longest_streak': longest_streak,
            'total_completions': len(self.completions)
        }

class Completion(db.Model):
    """Task completion record"""
    id = db.Column(db.Integer, primary_key=True)
    task_id = db.Column(db.Integer, db.ForeignKey('task.id'), nullable=False, index=True)
    completed_date = db.Column(db.Date, nullable=False, index=True)  # Store as DATE to avoid timezone issues
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Unique constraint: one completion per day per task
    __table_args__ = (db.UniqueConstraint('task_id', 'completed_date', name='unique_task_completion_per_day'),)
    
    def to_dict(self):
        return {
            'id': self.id,
            'task_id': self.task_id,
            'completed_date': self.completed_date.isoformat(),
            'timestamp': self.timestamp.isoformat()
        }

class Badge(db.Model):
    """Achievement badge model"""
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(80), unique=True, nullable=False)
    description = db.Column(db.Text, nullable=True)
    icon = db.Column(db.String(50), default='🏆')  # Emoji or icon name
    requirement_type = db.Column(db.String(20), nullable=False)  # 'streak' or 'total'
    requirement_value = db.Column(db.Integer, nullable=False)  # e.g., 7 for 7-day streak
    
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'description': self.description,
            'icon': self.icon,
            'requirement_type': self.requirement_type,
            'requirement_value': self.requirement_value
        }

class Note(db.Model):
    """Daily note/task model for notepad feature"""
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False, index=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=True)
    is_completed = db.Column(db.Boolean, default=False)
    deadline = db.Column(db.DateTime, nullable=True)
    completed_at = db.Column(db.DateTime, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    priority = db.Column(db.String(10), default='medium')  # low, medium, high
    
    # Relationship
    user = db.relationship('User', backref=db.backref('notes', lazy=True, cascade='all, delete-orphan'))
    
    def to_dict(self):
        return {
            'id': self.id,
            'title': self.title,
            'description': self.description,
            'is_completed': self.is_completed,
            'deadline': self.deadline.isoformat() if self.deadline else None,
            'completed_at': self.completed_at.isoformat() if self.completed_at else None,
            'created_at': self.created_at.isoformat(),
            'priority': self.priority,
            'is_overdue': self.is_overdue()
        }
    
    def is_overdue(self):
        """Check if note is overdue (deadline passed and not completed)"""
        if self.deadline and not self.is_completed:
            return datetime.utcnow() > self.deadline
        return False
