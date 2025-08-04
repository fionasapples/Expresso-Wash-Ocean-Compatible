"""
Additional Splashtop routes for automatic assignment prompts.
"""

from flask import Blueprint, request, jsonify, session, current_app
from routes.auth import login_required
import logging

splashtop_prompts_bp = Blueprint('splashtop_prompts', __name__)
logger = logging.getLogger(__name__)

@splashtop_prompts_bp.route('/add-url', methods=['POST'])
@login_required
def add_client_splashtop_url():
    """Add a Splashtop URL for a client from the prompt."""
    username = session.get('username')
    data = request.get_json()
    
    print(f"🔗 ADD SPLASHTOP URL ROUTE ACCESSED - User: {username}")
    print(f"🔗 Request data: {data}")
    
    if not data or 'client_name' not in data or 'splashtop_url' not in data:
        return jsonify({
            'success': False,
            'message': 'Client name and Splashtop URL are required.'
        }), 400
    
    client_name = data['client_name']
    splashtop_url = data['splashtop_url']
    client_id = data.get('client_id')
    
    # Validate URL format
    if not splashtop_url.startswith('https://my.splashtop.com/w/web_client/'):
        return jsonify({
            'success': False,
            'message': 'Invalid Splashtop URL format. Must be a my.splashtop.com web client URL.'
        }), 400
    
    try:
        # Add to master mapping
        mapping_success = current_app.db.sync_add_client_splashtop_mapping(client_name, splashtop_url)
        if not mapping_success:
            return jsonify({
                'success': False,
                'message': 'Failed to save Splashtop mapping.'
            }), 500
        
        # Update the specific client if client_id provided
        if client_id:
            update_success = current_app.db.sync_update_client_splashtop_url(client_id, splashtop_url)
            if not update_success:
                print(f"⚠️ Warning: Failed to update client {client_id} with new URL")
        
        print(f"✅ SPLASHTOP URL ADDED: {client_name} -> {splashtop_url[:50]}...")
        logger.info(f"User {username} added Splashtop URL for {client_name}")
        
        return jsonify({
            'success': True,
            'message': f'Splashtop URL saved for {client_name}!',
            'client_name': client_name,
            'splashtop_url': splashtop_url
        })
        
    except Exception as e:
        print(f"❌ ADD URL EXCEPTION: {str(e)}")
        logger.error(f"Error adding Splashtop URL for {client_name}: {e}")
        return jsonify({
            'success': False,
            'message': 'An error occurred while saving the Splashtop URL.'
        }), 500

@splashtop_prompts_bp.route('/snooze', methods=['POST'])
@login_required
def snooze_client_prompt():
    """Snooze Splashtop prompts for a client for 3 days."""
    username = session.get('username')
    data = request.get_json()
    
    print(f"😴 SNOOZE SPLASHTOP PROMPT ROUTE ACCESSED - User: {username}")
    print(f"😴 Request data: {data}")
    
    if not data or 'client_name' not in data:
        return jsonify({
            'success': False,
            'message': 'Client name is required.'
        }), 400
    
    client_name = data['client_name']
    
    try:
        success = current_app.db.sync_snooze_client_prompt(client_name, 3)
        if success:
            print(f"😴 SPLASHTOP PROMPT SNOOZED: {client_name} for 3 days")
            logger.info(f"User {username} snoozed Splashtop prompt for {client_name}")
            return jsonify({
                'success': True,
                'message': f'Splashtop prompts snoozed for {client_name} (3 days)',
                'client_name': client_name
            })
        else:
            return jsonify({
                'success': False,
                'message': 'Failed to snooze prompt.'
            }), 500
            
    except Exception as e:
        print(f"❌ SNOOZE EXCEPTION: {str(e)}")
        logger.error(f"Error snoozing prompt for {client_name}: {e}")
        return jsonify({
            'success': False,
            'message': 'An error occurred while snoozing the prompt.'
        }), 500
