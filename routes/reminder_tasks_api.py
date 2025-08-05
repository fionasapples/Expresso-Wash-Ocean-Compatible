"""
Reminder Tasks API for Discord Wash Bot Web Application.

import sys
from pathlib import Path

# Add project root to Python path dynamically
project_root = Path(__file__).parent.parent.absolute()
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

This module handles all reminder task operations including:
- Getting active reminder tasks for dashboard bulletins
- Completing reminder tasks
- Task status management
- Reminder task history and reporting
"""

from flask import Blueprint, request, jsonify, session
from functools import wraps
import sqlite3
import logging
from datetime import datetime, timedelta
from routes.auth import api_login_required

# Import database configuration
try:
    import sys
    
    from config import DATABASE_PATH
except ImportError:
    # Dynamic database path for routes
    from pathlib import Path
    project_root = Path(__file__).parent.parent.absolute()
    DATABASE_PATH = str(project_root / "client_tracking.db")

reminder_tasks_api_bp = Blueprint('reminder_tasks_api', __name__, url_prefix='/api/reminders')
logger = logging.getLogger(__name__)

@reminder_tasks_api_bp.route('/active', methods=['GET'])
@api_login_required
def get_reminder_tasks():
    """Get active reminder tasks for dashboard bulletins."""
    try:
        conn = sqlite3.connect(DATABASE_PATH)
        cursor = conn.cursor()
        
        # Ensure reminder_tasks table exists
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS reminder_tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                client_name TEXT NOT NULL,
                task_type TEXT NOT NULL,
                due_date DATE NOT NULL,
                status TEXT DEFAULT 'pending',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                completed_at TIMESTAMP NULL,
                proof_uploaded BOOLEAN DEFAULT 0,
                proof_uploaded_at TIMESTAMP NULL,
                notes TEXT
            )
        """)
        
        # Get active (pending) reminder tasks
        cursor.execute("""
            SELECT 
                rt.id, rt.client_name, rt.task_type, rt.due_date, 
                rt.status, rt.created_at, rt.completed_at,
                rt.proof_uploaded, rt.proof_uploaded_at, rt.notes,
                cm.bank_name, cm.credit_cards, cm.payment_due_date
            FROM reminder_tasks rt
            LEFT JOIN client_master cm ON rt.client_name = cm.client_name
            WHERE rt.status IN ('pending', 'overdue')
            ORDER BY rt.due_date ASC, rt.created_at ASC
        """)
        
        tasks = []
        current_date = datetime.now().date()
        
        for row in cursor.fetchall():
            task_id, client_name, task_type, due_date, status, created_at, completed_at, proof_uploaded, proof_uploaded_at, notes, bank_name, credit_cards, payment_due_date = row
            
            # Parse due date
            due_date_obj = datetime.strptime(due_date, '%Y-%m-%d').date()
            days_until_due = (due_date_obj - current_date).days
            
            # Determine if overdue
            is_overdue = days_until_due < 0
            if is_overdue and status != 'overdue':
                # Update status to overdue
                cursor.execute("""
                    UPDATE reminder_tasks SET status = 'overdue' WHERE id = ?
                """, (task_id,))
                status = 'overdue'
            
            # Determine priority
            if is_overdue:
                priority = 'high'
            elif days_until_due <= 1:
                priority = 'medium'
            else:
                priority = 'low'
            
            tasks.append({
                'id': task_id,
                'client_name': client_name,
                'task_type': task_type,
                'due_date': due_date,
                'status': status,
                'priority': priority,
                'days_until_due': days_until_due,
                'is_overdue': is_overdue,
                'created_at': created_at,
                'completed_at': completed_at,
                'proof_uploaded': bool(proof_uploaded),
                'proof_uploaded_at': proof_uploaded_at,
                'notes': notes,
                'client_info': {
                    'bank_name': bank_name,
                    'credit_cards': credit_cards,
                    'payment_due_date': payment_due_date
                }
            })
        
        conn.commit()
        conn.close()
        
        return jsonify({
            "success": True,
            "data": tasks,
            "count": len(tasks),
            "summary": {
                "overdue": len([t for t in tasks if t['is_overdue']]),
                "due_today": len([t for t in tasks if t['days_until_due'] == 0]),
                "due_soon": len([t for t in tasks if 0 < t['days_until_due'] <= 3])
            }
        })
        
    except sqlite3.Error as e:
        logger.error(f"Database error getting reminder tasks: {e}")
        return jsonify({
            "success": False,
            "error": "Database error occurred"
        }), 500
    except Exception as e:
        logger.error(f"Unexpected error getting reminder tasks: {e}")
        return jsonify({
            "success": False,
            "error": "Internal server error"
        }), 500

@reminder_tasks_api_bp.route('/complete/<int:task_id>', methods=['POST'])
@api_login_required
def complete_reminder_task(task_id):
    """Mark a reminder task as completed."""
    try:
        data = request.get_json() or {}
        notes = data.get('notes', '')
        
        conn = sqlite3.connect(DATABASE_PATH)
        cursor = conn.cursor()
        
        # Check if task exists and is not already completed
        cursor.execute("""
            SELECT id, client_name, task_type, status 
            FROM reminder_tasks 
            WHERE id = ?
        """, (task_id,))
        
        task = cursor.fetchone()
        if not task:
            conn.close()
            return jsonify({
                "success": False,
                "error": "Reminder task not found"
            }), 404
        
        task_id_db, client_name, task_type, current_status = task
        
        if current_status == 'completed':
            conn.close()
            return jsonify({
                "success": False,
                "error": "Task is already completed"
            }), 400
        
        # Mark task as completed
        cursor.execute("""
            UPDATE reminder_tasks 
            SET status = 'completed', completed_at = CURRENT_TIMESTAMP, notes = ?
            WHERE id = ?
        """, (notes, task_id))
        
        conn.commit()
        conn.close()
        
        logger.info(f"Reminder task {task_id} completed for client {client_name}")
        
        return jsonify({
            "success": True,
            "message": f"Reminder task completed for {client_name}",
            "task_id": task_id,
            "client_name": client_name,
            "task_type": task_type
        })
        
    except sqlite3.Error as e:
        logger.error(f"Database error completing reminder task: {e}")
        return jsonify({
            "success": False,
            "error": "Database error occurred"
        }), 500
    except Exception as e:
        logger.error(f"Unexpected error completing reminder task: {e}")
        return jsonify({
            "success": False,
            "error": "Internal server error"
        }), 500

@reminder_tasks_api_bp.route('/completed', methods=['GET'])
@api_login_required
def get_completed_reminder_tasks():
    """Get completed reminder tasks with uploaded proofs for admin viewing."""
    try:
        conn = sqlite3.connect(DATABASE_PATH)
        cursor = conn.cursor()
        
        # Get completed tasks with proof uploads
        cursor.execute("""
            SELECT 
                rt.id, rt.client_name, rt.task_type, rt.due_date,
                rt.completed_at, rt.proof_uploaded, rt.proof_uploaded_at, rt.notes,
                pp.filename, pp.filepath, pp.file_size
            FROM reminder_tasks rt
            LEFT JOIN payment_proofs pp ON rt.id = pp.task_id
            WHERE rt.status = 'completed'
            ORDER BY rt.completed_at DESC
            LIMIT 50
        """)
        
        tasks = []
        for row in cursor.fetchall():
            task_id, client_name, task_type, due_date, completed_at, proof_uploaded, proof_uploaded_at, notes, filename, filepath, file_size = row
            
            tasks.append({
                'id': task_id,
                'client_name': client_name,
                'task_type': task_type,
                'due_date': due_date,
                'completed_at': completed_at,
                'proof_uploaded': bool(proof_uploaded),
                'proof_uploaded_at': proof_uploaded_at,
                'notes': notes,
                'proof_file': {
                    'filename': filename,
                    'filepath': filepath,
                    'file_size': file_size
                } if filename else None
            })
        
        conn.close()
        
        return jsonify({
            "success": True,
            "data": tasks,
            "count": len(tasks)
        })
        
    except sqlite3.Error as e:
        logger.error(f"Database error getting completed reminder tasks: {e}")
        return jsonify({
            "success": False,
            "error": "Database error occurred"
        }), 500
    except Exception as e:
        logger.error(f"Unexpected error getting completed reminder tasks: {e}")
        return jsonify({
            "success": False,
            "error": "Internal server error"
        }), 500

@reminder_tasks_api_bp.route('/create', methods=['POST'])
@api_login_required
def create_reminder_task():
    """Create a new reminder task."""
    try:
        data = request.get_json()
        if not data:
            return jsonify({
                "success": False,
                "error": "No data provided"
            }), 400
        
        # Validate required fields
        required_fields = ['client_name', 'task_type', 'due_date']
        for field in required_fields:
            if field not in data or not data[field]:
                return jsonify({
                    "success": False,
                    "error": f"Missing required field: {field}"
                }), 400
        
        client_name = data['client_name']
        task_type = data['task_type']
        due_date = data['due_date']
        notes = data.get('notes', '')
        
        # Validate task type
        allowed_task_types = ['payment_reminder', 'credit_card_update', 'account_review', 'custom']
        if task_type not in allowed_task_types:
            return jsonify({
                "success": False,
                "error": f"Invalid task type. Allowed: {', '.join(allowed_task_types)}"
            }), 400
        
        # Validate due date format
        try:
            datetime.strptime(due_date, '%Y-%m-%d')
        except ValueError:
            return jsonify({
                "success": False,
                "error": "Invalid due date format. Use YYYY-MM-DD"
            }), 400
        
        conn = sqlite3.connect(DATABASE_PATH)
        cursor = conn.cursor()
        
        # Check if client exists
        cursor.execute("SELECT client_name FROM client_master WHERE client_name = ?", (client_name,))
        if not cursor.fetchone():
            conn.close()
            return jsonify({
                "success": False,
                "error": "Client not found"
            }), 404
        
        # Create reminder task
        cursor.execute("""
            INSERT INTO reminder_tasks (client_name, task_type, due_date, notes)
            VALUES (?, ?, ?, ?)
        """, (client_name, task_type, due_date, notes))
        
        task_id = cursor.lastrowid
        conn.commit()
        conn.close()
        
        logger.info(f"Created reminder task {task_id} for client {client_name}")
        
        return jsonify({
            "success": True,
            "message": f"Reminder task created for {client_name}",
            "task_id": task_id,
            "client_name": client_name,
            "task_type": task_type,
            "due_date": due_date
        })
        
    except sqlite3.Error as e:
        logger.error(f"Database error creating reminder task: {e}")
        return jsonify({
            "success": False,
            "error": "Database error occurred"
        }), 500
    except Exception as e:
        logger.error(f"Unexpected error creating reminder task: {e}")
        return jsonify({
            "success": False,
            "error": "Internal server error"
        }), 500

@reminder_tasks_api_bp.route('/delete/<int:task_id>', methods=['DELETE'])
@api_login_required
def delete_reminder_task(task_id):
    """Delete a reminder task (admin only)."""
    try:
        # Check admin privileges
        username = session.get('username', '').lower()
        if username != 'whenthepawn24':
            return jsonify({
                "success": False,
                "error": "Admin privileges required"
            }), 403
        
        conn = sqlite3.connect(DATABASE_PATH)
        cursor = conn.cursor()
        
        # Check if task exists
        cursor.execute("""
            SELECT id, client_name, task_type 
            FROM reminder_tasks 
            WHERE id = ?
        """, (task_id,))
        
        task = cursor.fetchone()
        if not task:
            conn.close()
            return jsonify({
                "success": False,
                "error": "Reminder task not found"
            }), 404
        
        task_id_db, client_name, task_type = task
        
        # Delete associated payment proofs first
        cursor.execute("DELETE FROM payment_proofs WHERE task_id = ?", (task_id,))
        
        # Delete reminder task
        cursor.execute("DELETE FROM reminder_tasks WHERE id = ?", (task_id,))
        
        conn.commit()
        conn.close()
        
        logger.info(f"Deleted reminder task {task_id} for client {client_name} by admin {username}")
        
        return jsonify({
            "success": True,
            "message": f"Reminder task deleted for {client_name}"
        })
        
    except sqlite3.Error as e:
        logger.error(f"Database error deleting reminder task: {e}")
        return jsonify({
            "success": False,
            "error": "Database error occurred"
        }), 500
    except Exception as e:
        logger.error(f"Unexpected error deleting reminder task: {e}")
        return jsonify({
            "success": False,
            "error": "Internal server error"
        }), 500
