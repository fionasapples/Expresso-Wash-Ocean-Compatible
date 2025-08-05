"""
Credit Card Management API for Discord Wash Bot Web Application.

import sys
from pathlib import Path

# Add project root to Python path dynamically
project_root = Path(__file__).parent.parent.absolute()
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

This module handles all credit card related operations including:
- Adding credit card information to clients
- Updating credit card details
- Managing payment due dates and bank information
- Credit card validation and error handling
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

credit_card_api_bp = Blueprint('credit_card_api', __name__, url_prefix='/api/credit-cards')
logger = logging.getLogger(__name__)

@credit_card_api_bp.route('/add/<client_name>', methods=['POST'])
@api_login_required
def add_credit_card_info(client_name):
    """Add credit card information for a client."""
    try:
        data = request.get_json()
        if not data:
            return jsonify({
                "success": False,
                "error": "No data provided"
            }), 400
        
        # Validate required fields
        required_fields = ['bank_name', 'credit_cards', 'payment_due_date']
        for field in required_fields:
            if field not in data or not data[field]:
                return jsonify({
                    "success": False,
                    "error": f"Missing required field: {field}"
                }), 400
        
        # Connect to database and update client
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
        
        # Update client with credit card information
        cursor.execute("""
            UPDATE client_master SET
                has_credit_card = 1,
                bank_name = ?,
                credit_cards = ?,
                payment_due_date = ?,
                reminders_enabled = 1
            WHERE client_name = ?
        """, (
            data['bank_name'],
            data['credit_cards'],
            data['payment_due_date'],
            client_name
        ))
        
        conn.commit()
        conn.close()
        
        logger.info(f"Added credit card info for client: {client_name}")
        
        return jsonify({
            "success": True,
            "message": f"Credit card information added for {client_name}"
        })
        
    except sqlite3.Error as e:
        logger.error(f"Database error adding credit card info: {e}")
        return jsonify({
            "success": False,
            "error": "Database error occurred"
        }), 500
    except Exception as e:
        logger.error(f"Unexpected error adding credit card info: {e}")
        return jsonify({
            "success": False,
            "error": "Internal server error"
        }), 500

@credit_card_api_bp.route('/update/<client_name>', methods=['PUT'])
@api_login_required
def update_credit_card_info(client_name):
    """Update credit card information for a client."""
    try:
        data = request.get_json()
        if not data:
            return jsonify({
                "success": False,
                "error": "No data provided"
            }), 400
        
        conn = sqlite3.connect(DATABASE_PATH)
        cursor = conn.cursor()
        
        # Check if client exists and has credit card info
        cursor.execute("""
            SELECT client_name, has_credit_card 
            FROM client_master 
            WHERE client_name = ?
        """, (client_name,))
        
        result = cursor.fetchone()
        if not result:
            conn.close()
            return jsonify({
                "success": False,
                "error": "Client not found"
            }), 404
        
        if not result[1]:  # has_credit_card is False
            conn.close()
            return jsonify({
                "success": False,
                "error": "Client does not have credit card information"
            }), 400
        
        # Build update query dynamically based on provided fields
        update_fields = []
        update_values = []
        
        allowed_fields = ['bank_name', 'credit_cards', 'payment_due_date', 'reminders_enabled']
        for field in allowed_fields:
            if field in data:
                update_fields.append(f"{field} = ?")
                update_values.append(data[field])
        
        if not update_fields:
            conn.close()
            return jsonify({
                "success": False,
                "error": "No valid fields to update"
            }), 400
        
        # Execute update
        update_values.append(client_name)
        cursor.execute(f"""
            UPDATE client_master SET {', '.join(update_fields)}
            WHERE client_name = ?
        """, update_values)
        
        conn.commit()
        conn.close()
        
        logger.info(f"Updated credit card info for client: {client_name}")
        
        return jsonify({
            "success": True,
            "message": f"Credit card information updated for {client_name}"
        })
        
    except sqlite3.Error as e:
        logger.error(f"Database error updating credit card info: {e}")
        return jsonify({
            "success": False,
            "error": "Database error occurred"
        }), 500
    except Exception as e:
        logger.error(f"Unexpected error updating credit card info: {e}")
        return jsonify({
            "success": False,
            "error": "Internal server error"
        }), 500

@credit_card_api_bp.route('/remove/<client_name>', methods=['DELETE'])
@api_login_required
def remove_credit_card_info(client_name):
    """Remove credit card information for a client."""
    try:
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
        
        # Remove credit card information
        cursor.execute("""
            UPDATE client_master SET
                has_credit_card = 0,
                bank_name = NULL,
                credit_cards = NULL,
                payment_due_date = NULL,
                reminders_enabled = 0
            WHERE client_name = ?
        """, (client_name,))
        
        conn.commit()
        conn.close()
        
        logger.info(f"Removed credit card info for client: {client_name}")
        
        return jsonify({
            "success": True,
            "message": f"Credit card information removed for {client_name}"
        })
        
    except sqlite3.Error as e:
        logger.error(f"Database error removing credit card info: {e}")
        return jsonify({
            "success": False,
            "error": "Database error occurred"
        }), 500
    except Exception as e:
        logger.error(f"Unexpected error removing credit card info: {e}")
        return jsonify({
            "success": False,
            "error": "Internal server error"
        }), 500

@credit_card_api_bp.route('/list', methods=['GET'])
@api_login_required
def get_credit_card_clients():
    """Get all clients with credit card information."""
    try:
        conn = sqlite3.connect(DATABASE_PATH)
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT client_name, bank_name, credit_cards, payment_due_date, reminders_enabled
            FROM client_master 
            WHERE has_credit_card = 1
            ORDER BY client_name
        """)
        
        clients = []
        for row in cursor.fetchall():
            clients.append({
                'client_name': row[0],
                'bank_name': row[1],
                'credit_cards': row[2],
                'payment_due_date': row[3],
                'reminders_enabled': bool(row[4])
            })
        
        conn.close()
        
        return jsonify({
            "success": True,
            "data": clients,
            "count": len(clients)
        })
        
    except sqlite3.Error as e:
        logger.error(f"Database error getting credit card clients: {e}")
        return jsonify({
            "success": False,
            "error": "Database error occurred"
        }), 500
    except Exception as e:
        logger.error(f"Unexpected error getting credit card clients: {e}")
        return jsonify({
            "success": False,
            "error": "Internal server error"
        }), 500
