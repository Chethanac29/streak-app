from models import db, Badge, User, Task
import logging

logger = logging.getLogger(__name__)

# Badge definitions
BADGE_DEFINITIONS = [
    {
        'name': '7-Day Streak',
        'description': 'Complete a task for 7 consecutive days',
        'icon': '🔥',
        'requirement_type': 'streak',
        'requirement_value': 7
    },
    {
        'name': '30-Day Streak',
        'description': 'Complete a task for 30 consecutive days',
        'icon': '⭐',
        'requirement_type': 'streak',
        'requirement_value': 30
    },
    {
        'name': '100-Day Streak',
        'description': 'Complete a task for 100 consecutive days',
        'icon': '👑',
        'requirement_type': 'streak',
        'requirement_value': 100
    },
    {
        'name': 'Century Club',
        'description': 'Reach 100 total completions across all tasks',
        'icon': '💯',
        'requirement_type': 'total',
        'requirement_value': 100
    },
    {
        'name': 'Task Master',
        'description': 'Create and maintain 5 different tasks',
        'icon': '🎯',
        'requirement_type': 'tasks',
        'requirement_value': 5
    }
]

def initialize_badges():
    """Initialize default badges in database"""
    for badge_def in BADGE_DEFINITIONS:
        existing = Badge.query.filter_by(name=badge_def['name']).first()
        if not existing:
            badge = Badge(**badge_def)
            db.session.add(badge)
    db.session.commit()

def check_and_award_streak_badges(user, current_streak):
    """
    Check if user should earn streak badges based on current streak.
    Awards multiple badges if milestone is reached.
    
    Args:
        user: User object
        current_streak: Current streak count
    """
    streak_badges = Badge.query.filter_by(requirement_type='streak').all()
    
    for badge in streak_badges:
        if current_streak >= badge.requirement_value:
            # Check if user already has this badge
            if badge not in user.badges:
                user.badges.append(badge)
                db.session.commit()

def check_and_award_total_badges(user):
    """
    Check if user should earn badges based on total completions.
    
    Args:
        user: User object
    """
    # Calculate total completions
    total_completions = 0
    for task in user.tasks:
        total_completions += len(task.completions)
    
    total_badges = Badge.query.filter_by(requirement_type='total').all()
    
    for badge in total_badges:
        if total_completions >= badge.requirement_value:
            if badge not in user.badges:
                user.badges.append(badge)
                db.session.commit()

def check_and_award_task_badges(user):
    """
    Check if user should earn badges based on number of tasks.
    
    Args:
        user: User object
    """
    try:
        logger.info(f"Checking task badges for user {user.id}")
        active_tasks = Task.query.filter_by(user_id=user.id, is_active=True).count()
        logger.info(f"User has {active_tasks} active tasks")
        
        task_badges = Badge.query.filter_by(requirement_type='tasks').all()
        logger.info(f"Found {len(task_badges)} task badges")
        
        for badge in task_badges:
            if active_tasks >= badge.requirement_value:
                if badge not in user.badges:
                    user.badges.append(badge)
                    db.session.commit()
                    logger.info(f"Awarded badge '{badge.name}' to user {user.id}")
    except Exception as e:
        logger.error(f"Error checking task badges: {str(e)}")
        import traceback
        logger.error(traceback.format_exc())

def get_user_badges(user):
    """Get all badges earned by user"""
    return [badge.to_dict() for badge in user.badges]
