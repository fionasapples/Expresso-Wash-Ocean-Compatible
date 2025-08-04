"""
Client management API routes for the Discord Wash Bot Web Application.

Handles client operations like claiming, completing, and reassigning clients.
"""

from flask import Blueprint, request, jsonify, session, current_app
from routes.auth import login_required
import logging
import traceback

clients_bp = Blueprint('clients', __name__)
logger = logging.getLogger(__name__)

@clients_bp.route('/js-error', methods=['POST'])
def log_js_error():
    """Log JavaScript errors and debugging information to Flask logs."""
    try:
        data = request.get_json()
        error_type = data.get('type', 'unknown')
        message = data.get('message', 'No message')
        filename = data.get('filename', 'unknown')
        lineno = data.get('lineno', 'unknown')
        stack = data.get('stack', 'No stack trace')
        user_agent = request.headers.get('User-Agent', 'Unknown')
        
        if error_type == 'error':
            logger.error(f"🚨 JAVASCRIPT ERROR: {message} | File: {filename} | Line: {lineno} | Stack: {stack} | UA: {user_agent}")
        elif error_type == 'debug':
            logger.info(f"🔧 JS DEBUG: {message}")
        elif error_type == 'click':
            logger.info(f"🖱️ JS CLICK: {message}")
        else:
            logger.info(f"📝 JS LOG: {message}")
            
        return jsonify({'success': True})
    except Exception as e:
        logger.error(f"Error logging JavaScript error: {e}")
        return jsonify({'success': False}), 500

@clients_bp.route('/<int:client_id>/claim', methods=['POST'])
@login_required
def claim_client(client_id):
    """Claim a client for the current user using the new modular database API."""
    username = session.get('username')
    
    print(f"🔧 CLAIM CLIENT ROUTE ACCESSED - Client ID: {client_id}, User: {username}")
    
    try:
        # Get client status first using new modular API
        client_status = current_app.db.sync_get_client_status(client_id)
        
        if not client_status.get('success'):
            print(f"❌ CLAIM FAILED: Client {client_id} not found")
            return jsonify({
                'success': False,
                'message': 'Client not found.'
            }), 404
        
        client = client_status['client']
        client_name = client.get('name', '')
        print(f"🔧 Attempting to claim client {client_id} ({client_name}) for {username}")
        
        # Claim the client using new modular API
        claim_result = current_app.db.sync_claim_client(client_id, username)
        print(f"🔧 Claim result: {claim_result}")
        
        if claim_result.get('success'):
            print(f"✅ CLAIM SUCCESS: User {username} claimed client {client_id} ({client_name})")
            
            # Get Splashtop URL if available
            splashtop_url = client.get('splashtop_url')
            splashtop_assigned = bool(splashtop_url)
            
            logger.info(f"User {username} claimed client {client_id} ({client_name})")
            
            response_data = {
                'success': True,
                'message': claim_result.get('message', f'Client {client_name} claimed successfully!'),
                'client_id': client_id,
                'client_name': client_name,
                'assigned_to': username,
                'assigned_at': claim_result.get('assigned_at'),
                'splashtop_assigned': splashtop_assigned,
                'splashtop_url': splashtop_url
            }
            
            if splashtop_assigned:
                response_data['message'] += ' Splashtop session ready!'
            
            return jsonify(response_data)
        else:
            print(f"❌ CLAIM FAILED: {claim_result.get('message')}")
            return jsonify({
                'success': False,
                'message': claim_result.get('message', 'Failed to claim client')
            }), 400
            
    except Exception as e:
        print(f"❌ CLAIM EXCEPTION: {str(e)}")
        print(f"❌ CLAIM TRACEBACK: {traceback.format_exc()}")
        logger.error(f"Error claiming client {client_id} for user {username}: {e}")
        logger.error(f"Traceback: {traceback.format_exc()}")
        return jsonify({
            'success': False,
            'message': 'An error occurred while claiming the client.'
        }), 500

@clients_bp.route('/<int:client_id>/complete', methods=['POST'])
@login_required
def complete_client(client_id):
    """Mark a client as complete."""
    username = session.get('username')
    
    try:
        # Complete the client (moves to audit log)
        success = current_app.db.sync_complete_client(client_id, username)
        
        if success:
            logger.info(f"User {username} completed client {client_id}")
            

            return jsonify({
                'success': True,
                'message': 'Client marked as complete!',
                'client_id': client_id
            })
        else:
            return jsonify({
                'success': False,
                'message': 'Failed to complete client. It may not be assigned to you.'
            }), 400
            
    except Exception as e:
        logger.error(f"Error completing client {client_id} for user {username}: {e}")
        return jsonify({
            'success': False,
            'message': 'An error occurred while completing the client.'
        }), 500

@clients_bp.route('/<int:client_id>/reassign', methods=['POST'])
@login_required
def reassign_client(client_id):
    """Reassign a client to another user."""
    username = session.get('username')
    data = request.get_json()
    
    print(f"🔧 REASSIGN CLIENT ROUTE ACCESSED - Client ID: {client_id}, User: {username}")
    print(f"🔧 Request data: {data}")
    
    if not data or 'new_assignee' not in data:
        print(f"❌ REASSIGN ERROR: Missing new_assignee in request data")
        return jsonify({
            'success': False,
            'message': 'New assignee username is required.'
        }), 400
    
    new_assignee = data['new_assignee'].strip()
    
    if not new_assignee:
        print(f"❌ REASSIGN ERROR: Empty new_assignee")
        return jsonify({
            'success': False,
            'message': 'New assignee username cannot be empty.'
        }), 400
    
    print(f"🔧 Attempting to reassign client {client_id} from {username} to {new_assignee}")
    
    try:
        # Reassign client directly in one step
        print(f"🔧 Reassigning client {client_id} from {username} to {new_assignee}")
        success = current_app.db.sync_reassign_client(client_id, username, new_assignee)
        print(f"🔧 Reassign result: {success}")
        
        if success:
            print(f"✅ REASSIGN SUCCESS: Client {client_id} reassigned from {username} to {new_assignee}")
            logger.info(f"User {username} reassigned client {client_id} to {new_assignee}")
            return jsonify({
                'success': True,
                'message': f'Client reassigned to {new_assignee}!',
                'client_id': client_id,
                'new_assignee': new_assignee
            })
        else:
            print(f"❌ REASSIGN FAILED: sync_reassign_client returned False")
            return jsonify({
                'success': False,
                'message': 'Failed to reassign client. Make sure the client is assigned to you.'
            }), 400
        
    except Exception as e:
        print(f"❌ REASSIGN EXCEPTION: {str(e)}")
        print(f"❌ REASSIGN TRACEBACK: {traceback.format_exc()}")
        logger.error(f"Error reassigning client {client_id} from {username} to {new_assignee}: {e}")
        logger.error(f"Traceback: {traceback.format_exc()}")
        return jsonify({
            'success': False,
            'message': 'An error occurred while reassigning the client.'
        }), 500

@clients_bp.route('/<int:client_id>/release', methods=['POST'])
@login_required
def release_client(client_id):
    """Release a client back to the available pool."""
    username = session.get('username')
    
    print(f"🔧 RELEASE CLIENT ROUTE ACCESSED - Client ID: {client_id}, User: {username}")
    
    try:
        print(f"🔧 Attempting to release client {client_id} from {username}")
        # Release the client (set to unassigned)
        success = current_app.db.sync_release_client(client_id, username)
        print(f"🔧 Release result: {success}")
        
        if success:
            print(f"✅ RELEASE SUCCESS: User {username} released client {client_id}")
            logger.info(f"User {username} released client {client_id}")
            return jsonify({
                'success': True,
                'message': 'Client released to available pool!',
                'client_id': client_id
            })
        else:
            print(f"❌ RELEASE FAILED: sync_assign_client returned False for client {client_id}")
            return jsonify({
                'success': False,
                'message': 'Failed to release client.'
            }), 400
            
    except Exception as e:
        print(f"❌ RELEASE EXCEPTION: {str(e)}")
        print(f"❌ RELEASE TRACEBACK: {traceback.format_exc()}")
        logger.error(f"Error releasing client {client_id} for user {username}: {e}")
        logger.error(f"Traceback: {traceback.format_exc()}")
        return jsonify({
            'success': False,
            'message': 'An error occurred while releasing the client.'
        }), 500

@clients_bp.route('/<int:client_id>/status', methods=['GET'])
@login_required
def get_client_status(client_id):
    """Get status of a specific client for testing purposes."""
    try:
        client = current_app.db.sync_get_client_by_id(client_id)
        if not client:
            return jsonify({
                'success': False,
                'message': 'Client not found'
            }), 404
        
        return jsonify({
            'success': True,
            'client_id': client['id'],
            'name': client['name'],
            'status': client['status'],
            'assigned_to': client['assigned_to'],
            'assigned_at': client['assigned_at']
        })
    except Exception as e:
        current_app.logger.error(f"Error getting client status: {e}")
        return jsonify({
            'success': False,
            'message': 'Internal server error'
        }), 500

@clients_bp.route('/available', methods=['GET'])
@login_required
def get_available_clients():
    """Get all available clients as JSON."""
    try:
        available_clients = current_app.db.sync_get_available_clients_grouped()
        return jsonify({
            'success': True,
            'clients': available_clients
        })
    except Exception as e:
        logger.error(f"Error getting available clients: {e}")
        return jsonify({
            'success': False,
            'message': 'Failed to get available clients.'
        }), 500

@clients_bp.route('/my-clients', methods=['GET'])
@login_required
def get_my_clients():
    """Get current user's clients as JSON."""
    username = session.get('username')
    
    try:
        user_clients = current_app.db.sync_get_user_clients(username)
        return jsonify({
            'success': True,
            'clients': user_clients
        })
    except Exception as e:
        logger.error(f"Error getting user clients for {username}: {e}")
        return jsonify({
            'success': False,
            'message': 'Failed to get your clients.'
        }), 500

@clients_bp.route('/delete-list', methods=['POST'])
@login_required
def delete_client_list():
    """Delete all clients from a specific website (client list)."""
    username = session.get('username')
    
    try:
        data = request.get_json()
        website_name = data.get('website_name')
        
        if not website_name:
            return jsonify({
                'success': False,
                'message': 'Website name is required.'
            }), 400
        
        logger.info(f"🗑️ DELETE LIST REQUEST: User {username} wants to delete '{website_name}' client list")
        
        # Get the website ID first
        website = current_app.db.sync_get_website_by_name(website_name)
        if not website:
            return jsonify({
                'success': False,
                'message': f'Website "{website_name}" not found.'
            }), 404
        
        website_id = website['id']
        
        # Get all clients in this website before deletion for count
        clients_in_website = current_app.db.sync_get_clients_by_website(website_id)
        client_count = len(clients_in_website)
        
        if client_count == 0:
            return jsonify({
                'success': False,
                'message': f'No clients found in "{website_name}" list.'
            }), 404
        
        # Delete all clients in this website
        success = current_app.db.sync_delete_clients_by_website(website_id)
        
        if success:
            logger.info(f"✅ DELETE LIST SUCCESS: User {username} deleted '{website_name}' list ({client_count} clients removed)")
            return jsonify({
                'success': True,
                'message': f'Successfully deleted "{website_name}" client list.',
                'clients_deleted': client_count,
                'website_name': website_name
            })
        else:
            logger.error(f"❌ DELETE LIST FAILED: Could not delete clients from '{website_name}' list")
            return jsonify({
                'success': False,
                'message': f'Failed to delete clients from "{website_name}" list.'
            }), 500
            
    except Exception as e:
        logger.error(f"Error deleting client list: {e}")
        logger.error(traceback.format_exc())
        return jsonify({
            'success': False,
            'message': 'An error occurred while deleting the client list.'
        }), 500
