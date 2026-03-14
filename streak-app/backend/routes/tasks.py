from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from datetime import date
import logging
from models import db, User, Task, Completion, Badge
from utils.streak_calc import calculate_current_streak, calculate_longest_streak, is_task_completed_today
from utils.badges import check_and_award_streak_badges, check_and_award_total_badges, check_and_award_task_badges, get_user_badges

logger = logging.getLogger(__name__)

tasks_bp = Blueprint('tasks', __name__, url_prefix='/api/tasks')

@tasks_bp.route('', methods=['GET'])
@jwt_required()
def get_tasks():
    """Get all tasks for current user with streak info"""
    try:
        logger.info("Fetching tasks...")
        user_id = int(get_jwt_identity())
        logger.info(f"User ID from token: {user_id}")
        
        user = User.query.get(user_id)
        logger.info(f"User found: {user}")
        
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        tasks = []
        for task in user.tasks:
            current_streak = calculate_current_streak(task.completions)
            longest_streak = calculate_longest_streak(task.completions)
            completed_today = is_task_completed_today(task.completions)
            
            task_dict = task.to_dict(current_streak, longest_streak)
            task_dict['completed_today'] = completed_today
            tasks.append(task_dict)
        
        logger.info(f"Found {len(tasks)} tasks")
        return jsonify(tasks), 200
        
    except Exception as e:
        logger.error(f"Error fetching tasks: {str(e)}")
        import traceback
        logger.error(traceback.format_exc())
        return jsonify({'error': str(e)}), 500

@tasks_bp.route('/<int:task_id>', methods=['GET'])
@jwt_required()
def get_task(task_id):
    """Get a specific task with details"""
    try:
        logger.info(f"Fetching task {task_id}...")
        user_id = int(get_jwt_identity())
        logger.info(f"User ID: {user_id}")
        
        task = Task.query.get(task_id)
        logger.info(f"Task found: {task is not None}")
        
        if not task or task.user_id != user_id:
            return jsonify({'error': 'Task not found'}), 404
        
        current_streak = calculate_current_streak(task.completions)
        longest_streak = calculate_longest_streak(task.completions)
        completed_today = is_task_completed_today(task.completions)
        
        task_dict = task.to_dict(current_streak, longest_streak)
        task_dict['completed_today'] = completed_today
        task_dict['history'] = [c.to_dict() for c in sorted(task.completions, key=lambda x: x.completed_date, reverse=True)[:30]]
        
        logger.info(f"Task {task_id} retrieved successfully")
        return jsonify(task_dict), 200
        
    except Exception as e:
        logger.error(f"Error fetching task {task_id}: {str(e)}")
        import traceback
        logger.error(traceback.format_exc())
        return jsonify({'error': str(e)}), 500

@tasks_bp.route('', methods=['POST'])
@jwt_required()
def create_task():
    """Create a new task"""
    try:
        logger.info("Creating new task...")
        user_id = int(get_jwt_identity())
        logger.info(f"User ID from token: {user_id}")
        
        user = User.query.get(user_id)
        logger.info(f"User found: {user}")
        
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        data = request.get_json()
        logger.info(f"Request data: {data}")
        
        if not data:
            return jsonify({'error': 'No data provided'}), 400
        
        if not data.get('name'):
            return jsonify({'error': 'Task name required'}), 400
        
        task = Task(
            user_id=user_id,
            name=data['name'],
            description=data.get('description', ''),
            category=data.get('category', 'general'),
            color=data.get('color', '#3B82F6')
        )
        
        db.session.add(task)
        db.session.commit()
        
        # Check task count badge
        check_and_award_task_badges(user)
        
        logger.info(f"Task created successfully: {task.id}")
        return jsonify(task.to_dict()), 201
        
    except Exception as e:
        db.session.rollback()
        logger.error(f"Error creating task: {str(e)}")
        import traceback
        logger.error(traceback.format_exc())
        return jsonify({'error': str(e)}), 500

@tasks_bp.route('/<int:task_id>', methods=['PUT'])
@jwt_required()
def update_task(task_id):
    """Update a task"""
    try:
        logger.info(f"Updating task {task_id}...")
        user_id = int(get_jwt_identity())
        logger.info(f"User ID: {user_id}")
        
        task = Task.query.get(task_id)
        logger.info(f"Task found: {task is not None}")
        
        if not task or task.user_id != user_id:
            return jsonify({'error': 'Task not found'}), 404
        
        data = request.get_json()
        logger.info(f"Update data: {data}")
        
        if 'name' in data:
            task.name = data['name']
        if 'description' in data:
            task.description = data['description']
        if 'category' in data:
            task.category = data['category']
        if 'color' in data:
            task.color = data['color']
        if 'is_active' in data:
            task.is_active = data['is_active']
        
        db.session.commit()
        
        current_streak = calculate_current_streak(task.completions)
        longest_streak = calculate_longest_streak(task.completions)
        
        logger.info(f"Task {task_id} updated successfully")
        return jsonify(task.to_dict(current_streak, longest_streak)), 200
        
    except Exception as e:
        db.session.rollback()
        logger.error(f"Error updating task {task_id}: {str(e)}")
        import traceback
        logger.error(traceback.format_exc())
        return jsonify({'error': str(e)}), 500

@tasks_bp.route('/<int:task_id>', methods=['DELETE'])
@jwt_required()
def delete_task(task_id):
    """Delete a task"""
    try:
        logger.info(f"Deleting task {task_id}...")
        user_id = int(get_jwt_identity())
        logger.info(f"User ID: {user_id}")
        
        task = Task.query.get(task_id)
        logger.info(f"Task found: {task is not None}")
        
        if not task or task.user_id != user_id:
            return jsonify({'error': 'Task not found'}), 404
        
        db.session.delete(task)
        db.session.commit()
        
        logger.info(f"Task {task_id} deleted successfully")
        return jsonify({'message': 'Task deleted'}), 200
        
    except Exception as e:
        db.session.rollback()
        logger.error(f"Error deleting task {task_id}: {str(e)}")
        import traceback
        logger.error(traceback.format_exc())
        return jsonify({'error': str(e)}), 500

@tasks_bp.route('/<int:task_id>/complete', methods=['POST'])
@jwt_required()
def complete_task(task_id):
    """Mark task as completed for today"""
    try:
        logger.info(f"Completing task {task_id}...")
        user_id = int(get_jwt_identity())
        logger.info(f"User ID: {user_id}")
        
        user = User.query.get(user_id)
        task = Task.query.get(task_id)
        logger.info(f"User found: {user is not None}, Task found: {task is not None}")
        
        if not task or task.user_id != user_id:
            return jsonify({'error': 'Task not found'}), 404
        
        today = date.today()
        logger.info(f"Today's date: {today}")
        
        # Check if already completed today
        existing_completion = Completion.query.filter_by(
            task_id=task_id,
            completed_date=today
        ).first()
        
        if existing_completion:
            logger.info(f"Task {task_id} already completed today")
            return jsonify({'error': 'Task already completed today', 'completed_today': True}), 409
        
        # Create completion record
        completion = Completion(task_id=task_id, completed_date=today)
        db.session.add(completion)
        db.session.commit()
        
        # Calculate new streak
        current_streak = calculate_current_streak(task.completions)
        
        # Check and award badges
        check_and_award_streak_badges(user, current_streak)
        check_and_award_total_badges(user)
        
        logger.info(f"Task {task_id} completed successfully with streak: {current_streak}")
        return jsonify({
            'message': 'Task completed',
            'current_streak': current_streak,
            'completed_today': True
        }), 200
        
    except Exception as e:
        db.session.rollback()
        logger.error(f"Error completing task {task_id}: {str(e)}")
        import traceback
        logger.error(traceback.format_exc())
        return jsonify({'error': str(e)}), 500

@tasks_bp.route('/<int:task_id>/uncomplete', methods=['POST'])
@jwt_required()
def uncomplete_task(task_id):
    """Mark task as NOT completed for today (undo completion)"""
    try:
        logger.info(f"Uncompleting task {task_id}...")
        user_id = int(get_jwt_identity())
        logger.info(f"User ID: {user_id}")
        
        user = User.query.get(user_id)
        task = Task.query.get(task_id)
        logger.info(f"User found: {user is not None}, Task found: {task is not None}")
        
        if not task or task.user_id != user_id:
            return jsonify({'error': 'Task not found'}), 404
        
        today = date.today()
        logger.info(f"Today's date: {today}")
        
        # Find and delete today's completion record
        existing_completion = Completion.query.filter_by(
            task_id=task_id,
            completed_date=today
        ).first()
        
        if not existing_completion:
            logger.info(f"Task {task_id} has no completion record for today")
            return jsonify({'error': 'Task not completed today'}), 404
        
        db.session.delete(existing_completion)
        db.session.commit()
        
        # Calculate new streak after removal
        current_streak = calculate_current_streak(task.completions)
        
        logger.info(f"Task {task_id} uncompleted successfully. New streak: {current_streak}")
        return jsonify({
            'message': 'Task completion removed',
            'current_streak': current_streak,
            'completed_today': False
        }), 200
        
    except Exception as e:
        db.session.rollback()
        logger.error(f"Error uncompleting task {task_id}: {str(e)}")
        import traceback
        logger.error(traceback.format_exc())
        return jsonify({'error': str(e)}), 500

@tasks_bp.route('/completions/<int:task_id>', methods=['GET'])
@jwt_required()
def get_task_completions(task_id):
    """Get completion history for a task"""
    try:
        logger.info(f"Fetching completions for task {task_id}...")
        user_id = int(get_jwt_identity())
        task = Task.query.get(task_id)
        logger.info(f"Task found: {task is not None}")
        
        if not task or task.user_id != user_id:
            return jsonify({'error': 'Task not found'}), 404
        
        completions = sorted(task.completions, key=lambda c: c.completed_date, reverse=True)
        logger.info(f"Found {len(completions)} completions")
        
        return jsonify([c.to_dict() for c in completions]), 200
        
    except Exception as e:
        logger.error(f"Error fetching task completions: {str(e)}")
        import traceback
        logger.error(traceback.format_exc())
        return jsonify({'error': str(e)}), 500

@tasks_bp.route('/<int:task_id>/stats', methods=['GET'])
@jwt_required()
def get_task_stats(task_id):
    """Get detailed stats for a task"""
    try:
        logger.info(f"Fetching stats for task {task_id}...")
        user_id = int(get_jwt_identity())
        task = Task.query.get(task_id)
        logger.info(f"Task found: {task is not None}")
        
        if not task or task.user_id != user_id:
            return jsonify({'error': 'Task not found'}), 404
        
        current_streak = calculate_current_streak(task.completions)
        longest_streak = calculate_longest_streak(task.completions)
        total_completions = len(task.completions)
        completed_today = is_task_completed_today(task.completions)
        
        logger.info(f"Task stats: streak={current_streak}, total={total_completions}")
        return jsonify({
            'task_id': task_id,
            'current_streak': current_streak,
            'longest_streak': longest_streak,
            'total_completions': total_completions,
            'completed_today': completed_today
        }), 200
        
    except Exception as e:
        logger.error(f"Error fetching task stats: {str(e)}")
        import traceback
        logger.error(traceback.format_exc())
        return jsonify({'error': str(e)}), 500
