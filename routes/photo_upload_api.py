"""
Photo Upload API for Discord Wash Bot Web Application.

import sys
from pathlib import Path

# Add project root to Python path dynamically
project_root = Path(__file__).parent.parent.absolute()
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

This module handles all photo proof upload operations including:
- Payment proof uploads for reminder tasks
- Photo validation and storage
- Upload history and management
- Admin photo review functionality
"""

from flask import Blueprint, request, jsonify, session
from functools import wraps
import sqlite3
import logging
import os
import base64
from datetime import datetime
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

photo_upload_api_bp = Blueprint('photo_upload_api', __name__, url_prefix='/api/photos')
logger = logging.getLogger(__name__)

# Configuration
# Dynamic upload folder path
from pathlib import Path
project_root = Path(__file__).parent.parent.absolute()
UPLOAD_FOLDER = project_root / "static" / "uploads"
UPLOAD_FOLDER.mkdir(parents=True, exist_ok=True)  # Ensure directory exists
UPLOAD_FOLDER = str(UPLOAD_FOLDER)  # Convert back to string for Flask
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp'}

def allowed_file(filename):
    """Check if file extension is allowed."""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@photo_upload_api_bp.route('/upload/<int:task_id>', methods=['POST'])
@api_login_required
def upload_payment_proof(task_id):
    """Upload photo proof for a completed reminder task."""
    try:
        # Ensure upload directory exists
        os.makedirs(UPLOAD_FOLDER, exist_ok=True)
        
        # Check if file was uploaded
        if 'photo' not in request.files:
            return jsonify({
                "success": False,
                "error": "No photo file provided"
            }), 400
        
        file = request.files['photo']
        if file.filename == '':
            return jsonify({
                "success": False,
                "error": "No file selected"
            }), 400
        
        # Validate file
        if not allowed_file(file.filename):
            return jsonify({
                "success": False,
                "error": "Invalid file type. Allowed: PNG, JPG, JPEG, GIF, WEBP"
            }), 400
        
        # Check file size
        file.seek(0, os.SEEK_END)
        file_size = file.tell()
        file.seek(0)
        
        if file_size > MAX_FILE_SIZE:
            return jsonify({
                "success": False,
                "error": "File too large. Maximum size: 10MB"
            }), 400
        
        # Connect to database and verify task
        conn = sqlite3.connect(DATABASE_PATH)
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT rt.id, rt.client_name, rt.task_type, rt.status, rt.completed_at
            FROM reminder_tasks rt
            WHERE rt.id = ?
        """, (task_id,))
        
        task = cursor.fetchone()
        if not task:
            conn.close()
            return jsonify({
                "success": False,
                "error": "Reminder task not found"
            }), 404
        
        task_id_db, client_name, task_type, status, completed_at = task
        
        if status != 'completed':
            conn.close()
            return jsonify({
                "success": False,
                "error": "Task must be completed before uploading proof"
            }), 400
        
        # Generate unique filename
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        file_extension = file.filename.rsplit('.', 1)[1].lower()
        filename = f"proof_{task_id}_{client_name}_{timestamp}.{file_extension}"
        filepath = os.path.join(UPLOAD_FOLDER, filename)
        
        # Save file
        file.save(filepath)
        
        # Store upload record in database
        cursor.execute("""
            INSERT INTO payment_proofs (
                task_id, client_name, filename, filepath, 
                file_size, uploaded_by, uploaded_at
            ) VALUES (?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
        """, (
            task_id,
            client_name,
            filename,
            filepath,
            file_size,
            session.get('username', 'unknown')
        ))
        
        # Update task with proof uploaded flag
        cursor.execute("""
            UPDATE reminder_tasks 
            SET proof_uploaded = 1, proof_uploaded_at = CURRENT_TIMESTAMP
            WHERE id = ?
        """, (task_id,))
        
        conn.commit()
        conn.close()
        
        logger.info(f"Payment proof uploaded for task {task_id}, client {client_name}")
        
        return jsonify({
            "success": True,
            "message": "Payment proof uploaded successfully",
            "filename": filename,
            "task_id": task_id,
            "client_name": client_name
        })
        
    except sqlite3.Error as e:
        logger.error(f"Database error uploading payment proof: {e}")
        return jsonify({
            "success": False,
            "error": "Database error occurred"
        }), 500
    except Exception as e:
        logger.error(f"Unexpected error uploading payment proof: {e}")
        return jsonify({
            "success": False,
            "error": "Internal server error"
        }), 500

@photo_upload_api_bp.route('/list', methods=['GET'])
@api_login_required
def get_payment_proofs():
    """Get all payment proofs for admin review."""
    try:
        conn = sqlite3.connect(DATABASE_PATH)
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT 
                pp.id, pp.task_id, pp.client_name, pp.filename, 
                pp.file_size, pp.uploaded_by, pp.uploaded_at,
                rt.task_type, rt.completed_at
            FROM payment_proofs pp
            LEFT JOIN reminder_tasks rt ON pp.task_id = rt.id
            ORDER BY pp.uploaded_at DESC
        """)
        
        proofs = []
        for row in cursor.fetchall():
            proofs.append({
                'id': row[0],
                'task_id': row[1],
                'client_name': row[2],
                'filename': row[3],
                'file_size': row[4],
                'uploaded_by': row[5],
                'uploaded_at': row[6],
                'task_type': row[7],
                'task_completed_at': row[8]
            })
        
        conn.close()
        
        return jsonify({
            "success": True,
            "data": proofs,
            "count": len(proofs)
        })
        
    except sqlite3.Error as e:
        logger.error(f"Database error getting payment proofs: {e}")
        return jsonify({
            "success": False,
            "error": "Database error occurred"
        }), 500
    except Exception as e:
        logger.error(f"Unexpected error getting payment proofs: {e}")
        return jsonify({
            "success": False,
            "error": "Internal server error"
        }), 500

@photo_upload_api_bp.route('/delete/<int:proof_id>', methods=['DELETE'])
@api_login_required
def delete_payment_proof(proof_id):
    """Delete a payment proof (admin only)."""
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
        
        # Get proof details
        cursor.execute("""
            SELECT id, task_id, filename, filepath 
            FROM payment_proofs 
            WHERE id = ?
        """, (proof_id,))
        
        proof = cursor.fetchone()
        if not proof:
            conn.close()
            return jsonify({
                "success": False,
                "error": "Payment proof not found"
            }), 404
        
        proof_id_db, task_id, filename, filepath = proof
        
        # Delete file from filesystem
        try:
            if os.path.exists(filepath):
                os.remove(filepath)
        except OSError as e:
            logger.warning(f"Could not delete file {filepath}: {e}")
        
        # Delete from database
        cursor.execute("DELETE FROM payment_proofs WHERE id = ?", (proof_id,))
        
        # Update task to remove proof uploaded flag
        cursor.execute("""
            UPDATE reminder_tasks 
            SET proof_uploaded = 0, proof_uploaded_at = NULL
            WHERE id = ?
        """, (task_id,))
        
        conn.commit()
        conn.close()
        
        logger.info(f"Deleted payment proof {proof_id} by admin {username}")
        
        return jsonify({
            "success": True,
            "message": "Payment proof deleted successfully"
        })
        
    except sqlite3.Error as e:
        logger.error(f"Database error deleting payment proof: {e}")
        return jsonify({
            "success": False,
            "error": "Database error occurred"
        }), 500
    except Exception as e:
        logger.error(f"Unexpected error deleting payment proof: {e}")
        return jsonify({
            "success": False,
            "error": "Internal server error"
        }), 500

@photo_upload_api_bp.route('/view/<int:proof_id>', methods=['GET'])
@api_login_required
def view_payment_proof(proof_id):
    """Get payment proof details for viewing."""
    try:
        conn = sqlite3.connect(DATABASE_PATH)
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT 
                pp.id, pp.task_id, pp.client_name, pp.filename, pp.filepath,
                pp.file_size, pp.uploaded_by, pp.uploaded_at,
                rt.task_type, rt.completed_at, rt.due_date
            FROM payment_proofs pp
            LEFT JOIN reminder_tasks rt ON pp.task_id = rt.id
            WHERE pp.id = ?
        """, (proof_id,))
        
        proof = cursor.fetchone()
        if not proof:
            conn.close()
            return jsonify({
                "success": False,
                "error": "Payment proof not found"
            }), 404
        
        conn.close()
        
        # Log admin access for audit trail
        username = session.get('username', 'unknown')
        log_admin_access(username, 'view_proof', proof_id, proof[2])
        
        return jsonify({
            "success": True,
            "data": {
                'id': proof[0],
                'task_id': proof[1],
                'client_name': proof[2],
                'filename': proof[3],
                'filepath': proof[4],
                'file_size': proof[5],
                'uploaded_by': proof[6],
                'uploaded_at': proof[7],
                'task_type': proof[8],
                'task_completed_at': proof[9],
                'task_due_date': proof[10]
            }
        })
        
    except sqlite3.Error as e:
        logger.error(f"Database error viewing payment proof: {e}")
        return jsonify({
            "success": False,
            "error": "Database error occurred"
        }), 500
    except Exception as e:
        logger.error(f"Unexpected error viewing payment proof: {e}")
        return jsonify({
            "success": False,
            "error": "Internal server error"
        }), 500

def log_admin_access(username, action, proof_id, client_name):
    """Log admin access to payment proofs for audit trail."""
    try:
        conn = sqlite3.connect(DATABASE_PATH)
        cursor = conn.cursor()
        
        cursor.execute("""
            INSERT INTO admin_audit_log (
                username, action, proof_id, client_name, timestamp
            ) VALUES (?, ?, ?, ?, CURRENT_TIMESTAMP)
        """, (username, action, proof_id, client_name))
        
        conn.commit()
        conn.close()
        
        logger.info(f"Admin access logged: {username} {action} proof {proof_id} for {client_name}")
        
    except sqlite3.Error as e:
        logger.error(f"Error logging admin access: {e}")
    except Exception as e:
        logger.error(f"Unexpected error logging admin access: {e}")
