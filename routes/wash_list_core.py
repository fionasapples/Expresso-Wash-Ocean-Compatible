"""
Wash List Core Creation Logic for the Discord Wash Bot Web Application.

Handles the core business logic for creating new wash lists (client lists) 
similar to the Discord bot's !wash command.
"""

from flask import Blueprint, request, jsonify, session, current_app
import logging
import traceback
import re

wash_list_core_bp = Blueprint('wash_list_core', __name__)
logger = logging.getLogger(__name__)

def create_wash_list_logic():
    """Core logic for creating a new wash list."""
    username = session.get('username')
    
    print(f"🚀 WASH LIST CREATE LOGIC - User: {username}")
    
    # Check if user is logged in
    if not username:
        print(f"❌ WASH LIST ERROR: No user session found")
        return {
            'success': False,
            'message': 'Authentication required'
        }, 401
    
    try:
        data = request.get_json()
        print(f"📝 Request data: {data}")
        
        # Validate input data
        website_name = data.get('website_name', '').strip()
        client_names_raw = data.get('client_names', [])
        
        print(f"🌐 Website: {website_name}")
        print(f"👥 Client names raw: {client_names_raw}")
        
        if not website_name:
            print(f"❌ WASH LIST ERROR: No website name provided")
            return {
                'success': False,
                'message': 'Website name is required'
            }, 400
        
        # Handle client names (frontend sends array, not string)
        if isinstance(client_names_raw, list):
            client_names = [name.strip() for name in client_names_raw if name and name.strip()]
        else:
            # Fallback: parse as string if needed
            client_names = parse_client_names(client_names_raw)
        
        print(f"✅ Parsed client names: {client_names}")
        
        if not client_names or len(client_names) == 0:
            print(f"❌ WASH LIST ERROR: No client names provided")
            return {
                'success': False,
                'message': 'At least one client name is required'
            }, 400
        
        # Create or get website
        db = current_app.db
        print(f"🔧 Step 1: Creating/getting website {website_name}")
        
        website_id = db.sync_get_or_create_website(website_name)
        print(f"🆔 Website ID: {website_id}")
        
        if not website_id:
            print(f"❌ WASH LIST ERROR: Failed to create/get website")
            return {
                'success': False,
                'message': 'Failed to create or access website'
            }, 500
        
        # Create clients
        print(f"👥 Step 2: Creating {len(client_names)} clients")
        client_ids = db.sync_create_clients(website_id, client_names)
        print(f"🆔 Created client IDs: {client_ids}")
        
        if not client_ids:
            print(f"❌ WASH LIST ERROR: Failed to create clients")
            return {
                'success': False,
                'message': 'Failed to create clients'
            }, 500
        
        print(f"🎉 WASH LIST SUCCESS: Created {len(client_ids)} clients for website {website_name}")
        
        return {
            'success': True,
            'message': f'Wash list created successfully! Added {len(client_ids)} clients to {website_name}',
            'website': website_name,
            'website_id': website_id,
            'clients_added': len(client_ids),
            'client_names': client_names
        }, 200
        
    except Exception as e:
        print(f"💥 WASH LIST EXCEPTION: {str(e)}")
        print(f"📋 WASH LIST TRACEBACK: {traceback.format_exc()}")
        logger.error(f"Error creating wash list: {e}")
        logger.error(f"Traceback: {traceback.format_exc()}")
        return {
            'success': False,
            'message': 'An error occurred while creating the wash list'
        }, 500

def parse_client_names(client_names_raw):
    """Parse and clean client names from various input formats."""
    if isinstance(client_names_raw, str):
        # Split by various delimiters and clean up
        client_names = re.split(r'[\n,;]+', client_names_raw)
        client_names = [name.strip() for name in client_names if name.strip()]
    elif isinstance(client_names_raw, list):
        client_names = [str(name).strip() for name in client_names_raw if str(name).strip()]
    else:
        client_names = []
    
    return client_names

def validate_wash_list_input(data):
    """Validate wash list creation input data."""
    if not data:
        return False, "No data provided"
    
    website_name = data.get('website_name', '').strip()
    if not website_name:
        return False, "Website name is required"
    
    client_names_raw = data.get('client_names', '')
    client_names = parse_client_names(client_names_raw)
    
    if not client_names or len(client_names) == 0:
        return False, "At least one client name is required"
    
    return True, "Valid input"
