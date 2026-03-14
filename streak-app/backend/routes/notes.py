import logging
from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from models import db, Note, User
from datetime import datetime

logger = logging.getLogger(__name__)
notes_bp = Blueprint('notes', __name__, url_prefix='/api/notes')

# Handle CORS preflight requests
@notes_bp.before_request
def handle_preflight():
    if request.method == "OPTIONS":
        return '', 204

@notes_bp.route('/', methods=['GET'])
@jwt_required()
def get_notes():
    """Get all notes for current user"""
    try:
        user_id = int(get_jwt_identity())
        logger.info(f"Fetching notes for user {user_id}")
        
        # Get filter parameter (all, active, completed)
        filter_type = request.args.get('filter', 'all')
        
        query = Note.query.filter_by(user_id=user_id)
        
        if filter_type == 'active':
            query = query.filter_by(is_completed=False)
        elif filter_type == 'completed':
            query = query.filter_by(is_completed=True)
        
        # Sort by: active first, then by deadline, then by created_at
        notes = query.order_by(
            Note.is_completed.asc(),
            Note.deadline.asc(),
            Note.created_at.desc()
        ).all()
        
        logger.info(f"Found {len(notes)} notes for user {user_id}")
        return jsonify({
            'notes': [note.to_dict() for note in notes],
            'count': len(notes)
        }), 200
        
    except Exception as e:
        logger.error(f"Error fetching notes: {str(e)}")
        import traceback
        logger.error(traceback.format_exc())
        return jsonify({'error': 'Failed to fetch notes'}), 500

@notes_bp.route('/', methods=['POST'])
@jwt_required()
def create_note():
    """Create new note"""
    try:
        user_id = int(get_jwt_identity())
        data = request.get_json()
        
        logger.info(f"Creating note for user {user_id}")
        logger.info(f"Note data: {data}")
        
        if not data.get('title') or data['title'].strip() == '':
            return jsonify({'error': 'Title is required'}), 400
        
        # Parse deadline if provided
        deadline = None
        if data.get('deadline'):
            try:
                deadline = datetime.fromisoformat(data['deadline'].replace('Z', '+00:00'))
            except:
                logger.warning(f"Invalid deadline format: {data.get('deadline')}")
        
        note = Note(
            user_id=user_id,
            title=data['title'].strip(),
            description=data.get('description', '').strip(),
            priority=data.get('priority', 'medium'),
            deadline=deadline
        )
        
        db.session.add(note)
        db.session.commit()
        
        logger.info(f"Note created successfully: {note.id}")
        return jsonify({
            'message': 'Note created successfully',
            'note': note.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        logger.error(f"Error creating note: {str(e)}")
        import traceback
        logger.error(traceback.format_exc())
        return jsonify({'error': 'Failed to create note'}), 500

@notes_bp.route('/<int:note_id>', methods=['PUT'])
@jwt_required()
def update_note(note_id):
    """Update note (toggle completion, edit details, etc)"""
    try:
        user_id = int(get_jwt_identity())
        data = request.get_json()
        
        note = Note.query.filter_by(id=note_id, user_id=user_id).first()
        if not note:
            return jsonify({'error': 'Note not found'}), 404
        
        logger.info(f"Updating note {note_id} for user {user_id}")
        
        # Update fields if provided
        if 'title' in data and data['title'].strip():
            note.title = data['title'].strip()
        
        if 'description' in data:
            note.description = data['description'].strip()
        
        if 'priority' in data:
            note.priority = data['priority']
        
        if 'deadline' in data:
            if data['deadline']:
                try:
                    note.deadline = datetime.fromisoformat(data['deadline'].replace('Z', '+00:00'))
                except:
                    logger.warning(f"Invalid deadline format: {data['deadline']}")
            else:
                note.deadline = None
        
        # Handle completion toggle
        if 'is_completed' in data:
            old_status = note.is_completed
            note.is_completed = data['is_completed']
            
            if data['is_completed'] and not old_status:
                # Mark as completed
                note.completed_at = datetime.utcnow()
                logger.info(f"Note {note_id} marked as completed")
            elif not data['is_completed'] and old_status:
                # Mark as incomplete
                note.completed_at = None
                logger.info(f"Note {note_id} marked as incomplete")
        
        db.session.commit()
        logger.info(f"Note {note_id} updated successfully")
        
        return jsonify({
            'message': 'Note updated successfully',
            'note': note.to_dict()
        }), 200
        
    except Exception as e:
        db.session.rollback()
        logger.error(f"Error updating note: {str(e)}")
        import traceback
        logger.error(traceback.format_exc())
        return jsonify({'error': 'Failed to update note'}), 500

@notes_bp.route('/<int:note_id>', methods=['DELETE'])
@jwt_required()
def delete_note(note_id):
    """Delete note"""
    try:
        user_id = int(get_jwt_identity())
        
        note = Note.query.filter_by(id=note_id, user_id=user_id).first()
        if not note:
            return jsonify({'error': 'Note not found'}), 404
        
        logger.info(f"Deleting note {note_id} for user {user_id}")
        
        db.session.delete(note)
        db.session.commit()
        
        logger.info(f"Note {note_id} deleted successfully")
        return jsonify({'message': 'Note deleted successfully'}), 200
        
    except Exception as e:
        db.session.rollback()
        logger.error(f"Error deleting note: {str(e)}")
        import traceback
        logger.error(traceback.format_exc())
        return jsonify({'error': 'Failed to delete note'}), 500

@notes_bp.route('/statistics', methods=['GET'])
@jwt_required()
def get_statistics():
    """Get note statistics for current user"""
    try:
        user_id = int(get_jwt_identity())
        
        total_notes = Note.query.filter_by(user_id=user_id).count()
        completed_notes = Note.query.filter_by(user_id=user_id, is_completed=True).count()
        pending_notes = total_notes - completed_notes
        
        # Count overdue notes
        from sqlalchemy import and_
        overdue_notes = Note.query.filter(
            and_(
                Note.user_id == user_id,
                Note.is_completed == False,
                Note.deadline < datetime.utcnow()
            )
        ).count()
        
        return jsonify({
            'total': total_notes,
            'completed': completed_notes,
            'pending': pending_notes,
            'overdue': overdue_notes
        }), 200
        
    except Exception as e:
        logger.error(f"Error fetching statistics: {str(e)}")
        return jsonify({'error': 'Failed to fetch statistics'}), 500
