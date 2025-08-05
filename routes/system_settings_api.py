"""
System Settings API for Discord Wash Bot Web Application.

import sys
from pathlib import Path

# Add project root to Python path dynamically
project_root = Path(__file__).parent.parent.absolute()
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

This module handles all system configuration and settings operations including:
- System setting management (get/update)
- Admin control endpoints
- Configuration validation
- Settings audit logging
"""

from flask import Blueprint, request, jsonify, session
from functools import wraps
import sqlite3
import logging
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

system_settings_api_bp = Blueprint('system_settings_api', __name__, url_prefix='/api/settings')
logger = logging.getLogger(__name__)

def require_admin(f):
    """Decorator to require admin privileges."""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        username = session.get('username', '').lower()
        if username != 'whenthepawn24':
            return jsonify({
                "success": False,
                "error": "Admin privileges required"
            }), 403
        return f(*args, **kwargs)
    return decorated_function

@system_settings_api_bp.route('/get/<setting_key>', methods=['GET'])
@api_login_required
@require_admin
def get_system_setting(setting_key):
    """Get a system setting value (admin only)."""
    try:
        # Validate setting key
        allowed_settings = [
            'reminder_system_enabled',
            'default_reminder_days',
            'max_reminder_attempts',
            'auto_complete_tasks',
            'email_notifications_enabled',
            'system_maintenance_mode'
        ]
        
        if setting_key not in allowed_settings:
            return jsonify({
                "success": False,
                "error": "Invalid setting key",
                "allowed_settings": allowed_settings
            }), 400
        
        conn = sqlite3.connect(DATABASE_PATH)
        cursor = conn.cursor()
        
        # Ensure system_settings table exists
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS system_settings (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                setting_key TEXT NOT NULL UNIQUE,
                setting_value TEXT NOT NULL,
                setting_type TEXT DEFAULT 'string',
                description TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Get setting value
        cursor.execute("""
            SELECT setting_value, setting_type, description, updated_at
            FROM system_settings 
            WHERE setting_key = ?
        """, (setting_key,))
        
        result = cursor.fetchone()
        conn.close()
        
        if result:
            setting_value, setting_type, description, updated_at = result
            
            # Convert value based on type
            if setting_type == 'boolean':
                setting_value = setting_value.lower() in ('true', '1', 'yes')
            elif setting_type == 'integer':
                setting_value = int(setting_value)
            elif setting_type == 'float':
                setting_value = float(setting_value)
            
            return jsonify({
                "success": True,
                "data": {
                    "setting_key": setting_key,
                    "setting_value": setting_value,
                    "setting_type": setting_type,
                    "description": description,
                    "updated_at": updated_at
                }
            })
        else:
            # Return default values for known settings
            defaults = {
                'reminder_system_enabled': {'value': True, 'type': 'boolean'},
                'default_reminder_days': {'value': 7, 'type': 'integer'},
                'max_reminder_attempts': {'value': 3, 'type': 'integer'},
                'auto_complete_tasks': {'value': False, 'type': 'boolean'},
                'email_notifications_enabled': {'value': False, 'type': 'boolean'},
                'system_maintenance_mode': {'value': False, 'type': 'boolean'}
            }
            
            if setting_key in defaults:
                return jsonify({
                    "success": True,
                    "data": {
                        "setting_key": setting_key,
                        "setting_value": defaults[setting_key]['value'],
                        "setting_type": defaults[setting_key]['type'],
                        "description": f"Default value for {setting_key}",
                        "updated_at": None
                    }
                })
            else:
                return jsonify({
                    "success": False,
                    "error": "Setting not found"
                }), 404
        
    except sqlite3.Error as e:
        logger.error(f"Database error getting system setting: {e}")
        return jsonify({
            "success": False,
            "error": "Database error occurred"
        }), 500
    except Exception as e:
        logger.error(f"Unexpected error getting system setting: {e}")
        return jsonify({
            "success": False,
            "error": "Internal server error"
        }), 500

@system_settings_api_bp.route('/update/<setting_key>', methods=['PUT'])
@api_login_required
@require_admin
def update_system_setting(setting_key):
    """Update a system setting value (admin only)."""
    try:
        data = request.get_json()
        if not data or 'value' not in data:
            return jsonify({
                "success": False,
                "error": "Setting value is required"
            }), 400
        
        # Validate setting key
        allowed_settings = [
            'reminder_system_enabled',
            'default_reminder_days',
            'max_reminder_attempts',
            'auto_complete_tasks',
            'email_notifications_enabled',
            'system_maintenance_mode'
        ]
        
        if setting_key not in allowed_settings:
            return jsonify({
                "success": False,
                "error": "Invalid setting key",
                "allowed_settings": allowed_settings
            }), 400
        
        setting_value = data['value']
        setting_type = data.get('type', 'string')
        description = data.get('description', '')
        
        # Validate setting type and value
        if setting_type == 'boolean':
            if not isinstance(setting_value, bool):
                return jsonify({
                    "success": False,
                    "error": "Boolean value required"
                }), 400
            setting_value = str(setting_value).lower()
        elif setting_type == 'integer':
            try:
                setting_value = str(int(setting_value))
            except (ValueError, TypeError):
                return jsonify({
                    "success": False,
                    "error": "Integer value required"
                }), 400
        elif setting_type == 'float':
            try:
                setting_value = str(float(setting_value))
            except (ValueError, TypeError):
                return jsonify({
                    "success": False,
                    "error": "Float value required"
                }), 400
        else:
            setting_value = str(setting_value)
        
        conn = sqlite3.connect(DATABASE_PATH)
        cursor = conn.cursor()
        
        # Ensure system_settings table exists
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS system_settings (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                setting_key TEXT NOT NULL UNIQUE,
                setting_value TEXT NOT NULL,
                setting_type TEXT DEFAULT 'string',
                description TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Insert or update setting
        cursor.execute("""
            INSERT OR REPLACE INTO system_settings (
                setting_key, setting_value, setting_type, description, updated_at
            ) VALUES (?, ?, ?, ?, CURRENT_TIMESTAMP)
        """, (setting_key, setting_value, setting_type, description))
        
        conn.commit()
        conn.close()
        
        # Log the setting change
        username = session.get('username', 'unknown')
        logger.info(f"System setting updated by {username}: {setting_key} = {setting_value}")
        
        return jsonify({
            "success": True,
            "message": f"System setting '{setting_key}' updated successfully",
            "data": {
                "setting_key": setting_key,
                "setting_value": setting_value,
                "setting_type": setting_type
            }
        })
        
    except sqlite3.Error as e:
        logger.error(f"Database error updating system setting: {e}")
        return jsonify({
            "success": False,
            "error": "Database error occurred"
        }), 500
    except Exception as e:
        logger.error(f"Unexpected error updating system setting: {e}")
        return jsonify({
            "success": False,
            "error": "Internal server error"
        }), 500

@system_settings_api_bp.route('/list', methods=['GET'])
@api_login_required
@require_admin
def list_system_settings():
    """Get all system settings (admin only)."""
    try:
        conn = sqlite3.connect(DATABASE_PATH)
        cursor = conn.cursor()
        
        # Ensure system_settings table exists
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS system_settings (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                setting_key TEXT NOT NULL UNIQUE,
                setting_value TEXT NOT NULL,
                setting_type TEXT DEFAULT 'string',
                description TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        cursor.execute("""
            SELECT setting_key, setting_value, setting_type, description, updated_at
            FROM system_settings 
            ORDER BY setting_key
        """)
        
        settings = []
        for row in cursor.fetchall():
            setting_key, setting_value, setting_type, description, updated_at = row
            
            # Convert value based on type
            if setting_type == 'boolean':
                setting_value = setting_value.lower() in ('true', '1', 'yes')
            elif setting_type == 'integer':
                setting_value = int(setting_value)
            elif setting_type == 'float':
                setting_value = float(setting_value)
            
            settings.append({
                'setting_key': setting_key,
                'setting_value': setting_value,
                'setting_type': setting_type,
                'description': description,
                'updated_at': updated_at
            })
        
        conn.close()
        
        return jsonify({
            "success": True,
            "data": settings,
            "count": len(settings)
        })
        
    except sqlite3.Error as e:
        logger.error(f"Database error listing system settings: {e}")
        return jsonify({
            "success": False,
            "error": "Database error occurred"
        }), 500
    except Exception as e:
        logger.error(f"Unexpected error listing system settings: {e}")
        return jsonify({
            "success": False,
            "error": "Internal server error"
        }), 500

@system_settings_api_bp.route('/reset/<setting_key>', methods=['POST'])
@api_login_required
@require_admin
def reset_system_setting(setting_key):
    """Reset a system setting to its default value (admin only)."""
    try:
        # Default values
        defaults = {
            'reminder_system_enabled': {'value': 'true', 'type': 'boolean'},
            'default_reminder_days': {'value': '7', 'type': 'integer'},
            'max_reminder_attempts': {'value': '3', 'type': 'integer'},
            'auto_complete_tasks': {'value': 'false', 'type': 'boolean'},
            'email_notifications_enabled': {'value': 'false', 'type': 'boolean'},
            'system_maintenance_mode': {'value': 'false', 'type': 'boolean'}
        }
        
        if setting_key not in defaults:
            return jsonify({
                "success": False,
                "error": "Invalid setting key"
            }), 400
        
        default_config = defaults[setting_key]
        
        conn = sqlite3.connect(DATABASE_PATH)
        cursor = conn.cursor()
        
        # Update setting to default value
        cursor.execute("""
            INSERT OR REPLACE INTO system_settings (
                setting_key, setting_value, setting_type, description, updated_at
            ) VALUES (?, ?, ?, ?, CURRENT_TIMESTAMP)
        """, (
            setting_key, 
            default_config['value'], 
            default_config['type'],
            f"Reset to default value"
        ))
        
        conn.commit()
        conn.close()
        
        # Log the reset
        username = session.get('username', 'unknown')
        logger.info(f"System setting reset by {username}: {setting_key} to default")
        
        return jsonify({
            "success": True,
            "message": f"System setting '{setting_key}' reset to default value",
            "data": {
                "setting_key": setting_key,
                "setting_value": default_config['value'],
                "setting_type": default_config['type']
            }
        })
        
    except sqlite3.Error as e:
        logger.error(f"Database error resetting system setting: {e}")
        return jsonify({
            "success": False,
            "error": "Database error occurred"
        }), 500
    except Exception as e:
        logger.error(f"Unexpected error resetting system setting: {e}")
        return jsonify({
            "success": False,
            "error": "Internal server error"
        }), 500
