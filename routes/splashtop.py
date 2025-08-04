"""
Splashtop Integration Routes for the Discord Wash Bot Web Application.

Handles Splashtop remote session launching and computer management.
"""

from flask import Blueprint, request, jsonify, session, current_app, redirect
from routes.auth import login_required
import logging
import traceback
import requests
import json
# Splashtop configuration - add to webapp_config.py if needed
SPLASHTOP_API_TOKEN = None  # Configure as needed
SPLASHTOP_API_ENDPOINT = None  # Configure as needed

splashtop_bp = Blueprint('splashtop', __name__)
logger = logging.getLogger(__name__)

@splashtop_bp.route('/launch-session/<int:client_id>', methods=['POST'])
@login_required
def launch_session(client_id):
    """Launch a Splashtop session for a client."""
    username = session.get('username')
    
    print(f"🖥️ SPLASHTOP LAUNCH SESSION - Client ID: {client_id}, User: {username}")
    
    try:
        # Get client details including Splashtop computer ID using modular database
        db = current_app.db
        client_status = db.sync_get_client_status(client_id)
        
        print(f"🖥️ Client status: {client_status}")
        
        if not client_status.get('success'):
            print(f"❌ SPLASHTOP ERROR: Client {client_id} not found")
            return jsonify({
                'success': False,
                'message': 'Client not found'
            }), 404
        
        client = client_status['client']
        
        # Check if client is assigned to current user
        if client.get('assigned_to') != username:
            print(f"❌ SPLASHTOP ERROR: Client {client_id} not assigned to {username}")
            return jsonify({
                'success': False,
                'message': 'You can only launch sessions for clients assigned to you'
            }), 403
        
        # Check if client has Splashtop session URL
        splashtop_session_url = client.get('splashtop_url')  # Get the actual URL from client_master join
        if not splashtop_session_url:
            print(f"❌ SPLASHTOP ERROR: No session URL for client {client_id}")
            return jsonify({
                'success': False,
                'message': 'This client does not have a Splashtop session URL configured',
                'needs_setup': True
            }), 400
        
        print(f"🖥️ Launching session with URL: {splashtop_session_url}")
        
        # Use the stored session URL directly
        session_url = splashtop_session_url
        
        print(f"✅ SPLASHTOP SUCCESS: Generated session URL for client {client_id}")
        
        return jsonify({
            'success': True,
            'message': 'Splashtop session ready to launch',
            'session_url': session_url,
            'client_name': client['name']
        })
        
    except Exception as e:
        print(f"❌ SPLASHTOP EXCEPTION: {str(e)}")
        print(f"❌ SPLASHTOP TRACEBACK: {traceback.format_exc()}")
        logger.error(f"Error launching Splashtop session: {e}")
        logger.error(f"Traceback: {traceback.format_exc()}")
        return jsonify({
            'success': False,
            'message': 'An error occurred while launching the session'
        }), 500

@splashtop_bp.route('/computers', methods=['GET'])
@login_required
def get_computers():
    """Get available Splashtop computers."""
    try:
        print(f"🖥️ GET SPLASHTOP COMPUTERS ROUTE ACCESSED")
        
        # For now, return mock data since we don't have API credentials
        # In production, this would call the Splashtop API
        computers = get_splashtop_computers()
        
        print(f"🖥️ Found {len(computers)} Splashtop computers")
        
        return jsonify({
            'success': True,
            'computers': computers
        })
        
    except Exception as e:
        print(f"❌ GET COMPUTERS EXCEPTION: {str(e)}")
        logger.error(f"Error getting Splashtop computers: {e}")
        return jsonify({
            'success': False,
            'message': 'An error occurred while getting computers'
        }), 500

@splashtop_bp.route('/assign-computer', methods=['POST'])
@login_required
def assign_computer():
    """Assign a Splashtop computer ID to a client."""
    username = session.get('username')
    
    print(f"🖥️ ASSIGN COMPUTER ROUTE ACCESSED - User: {username}")
    
    try:
        data = request.get_json()
        print(f"🖥️ Request data: {data}")
        
        client_id = data.get('client_id')
        session_url = data.get('session_url', '').strip()
        
        if not client_id or not session_url:
            print(f"❌ ASSIGN URL ERROR: Missing client_id or session_url")
            return jsonify({
                'success': False,
                'message': 'Client ID and Splashtop session URL are required'
            }), 400
        
        # Validate URL format
        if not session_url.startswith('https://my.splashtop.com/w/web_client/'):
            print(f"❌ ASSIGN URL ERROR: Invalid URL format")
            return jsonify({
                'success': False,
                'message': 'Please enter a valid Splashtop session URL (https://my.splashtop.com/w/web_client/...)'
            }), 400
        
        # Update client with Splashtop session URL
        db = current_app.db
        success = db.sync_update_client_splashtop_url(client_id, session_url)
        
        if success:
            print(f"✅ ASSIGN URL SUCCESS: Client {client_id} assigned session URL {session_url}")
            return jsonify({
                'success': True,
                'message': f'Splashtop session URL assigned successfully',
                'client_id': client_id,
                'session_url': session_url
            })
        else:
            print(f"❌ ASSIGN URL FAILED: Database update failed")
            return jsonify({
                'success': False,
                'message': 'Failed to assign session URL'
            }), 500
        
    except Exception as e:
        print(f"❌ ASSIGN COMPUTER EXCEPTION: {str(e)}")
        print(f"❌ ASSIGN COMPUTER TRACEBACK: {traceback.format_exc()}")
        logger.error(f"Error assigning computer: {e}")
        logger.error(f"Traceback: {traceback.format_exc()}")
        return jsonify({
            'success': False,
            'message': 'An error occurred while assigning computer'
        }), 500

def generate_splashtop_url(computer_id, client_name):
    """Generate Splashtop web session URL."""
    # Splashtop web client format: https://my.splashtop.com/w/web_client/computer_id
    # This will open the Splashtop web client in a new browser window
    return f"https://my.splashtop.com/w/web_client/{computer_id}"

def get_splashtop_computers():
    """Get available Splashtop computers (mock data for now)."""
    # In production, this would call the Splashtop API
    # For now, return mock data for testing
    return [
        {
            'id': 'COMP-001',
            'name': 'Main Workstation',
            'status': 'online',
            'os': 'Windows 11'
        },
        {
            'id': 'COMP-002', 
            'name': 'Development Server',
            'status': 'online',
            'os': 'Windows Server 2022'
        },
        {
            'id': 'COMP-003',
            'name': 'Testing Machine',
            'status': 'offline',
            'os': 'Windows 10'
        }
    ]
