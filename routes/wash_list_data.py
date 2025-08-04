"""
Wash List Data Management for the Discord Wash Bot Web Application.

Handles data operations for wash lists including website management,
client data retrieval, and database interactions.
"""

from flask import Blueprint, jsonify, current_app
import logging
import traceback

wash_list_data_bp = Blueprint('wash_list_data', __name__)
logger = logging.getLogger(__name__)

def get_websites_data():
    """Get all available websites for wash list creation."""
    try:
        print(f"🌐 GET WEBSITES DATA ACCESSED")
        
        db = current_app.db
        websites = db.sync_get_all_websites()
        
        print(f"📊 Found {len(websites)} websites")
        
        return {
            'success': True,
            'websites': websites
        }, 200
        
    except Exception as e:
        print(f"💥 GET WEBSITES EXCEPTION: {str(e)}")
        logger.error(f"Error getting websites: {e}")
        return {
            'success': False,
            'message': 'An error occurred while getting websites'
        }, 500

def get_splashtop_clients_data():
    """Get all Splashtop clients in alphabetical order for wash list creation."""
    try:
        print(f"👥 GET SPLASHTOP CLIENTS DATA ACCESSED")
        
        # Get all Splashtop clients in alphabetical order
        splashtop_clients = current_app.db.sync_get_all_splashtop_clients()
        
        print(f"📊 Found {len(splashtop_clients)} Splashtop clients")
        
        return {
            'success': True,
            'clients': splashtop_clients
        }, 200
        
    except Exception as e:
        print(f"💥 GET SPLASHTOP CLIENTS EXCEPTION: {str(e)}")
        logger.error(f"Error getting Splashtop clients: {e}")
        logger.error(traceback.format_exc())
        return {
            'success': False,
            'message': 'Failed to get Splashtop clients'
        }, 500

def validate_website_data(website_name):
    """Validate if a website exists or can be created."""
    try:
        print(f"🔍 VALIDATE WEBSITE DATA: {website_name}")
        
        if not website_name or not website_name.strip():
            return {
                'success': False,
                'message': 'Website name is required'
            }, 400
        
        website_name = website_name.strip()
        db = current_app.db
        
        # Check if website already exists
        existing_websites = db.sync_get_all_websites()
        existing_names = [w.get('name', '').lower() for w in existing_websites]
        
        if website_name.lower() in existing_names:
            print(f"✅ Website '{website_name}' already exists")
            return {
                'success': True,
                'exists': True,
                'message': f"Website '{website_name}' already exists",
                'website_name': website_name
            }, 200
        else:
            print(f"🆕 Website '{website_name}' is new and can be created")
            return {
                'success': True,
                'exists': False,
                'message': f"Website '{website_name}' will be created",
                'website_name': website_name
            }, 200
        
    except Exception as e:
        print(f"💥 VALIDATE WEBSITE EXCEPTION: {str(e)}")
        logger.error(f"Error validating website: {e}")
        logger.error(traceback.format_exc())
        return {
            'success': False,
            'message': 'An error occurred while validating the website'
        }, 500

def get_website_statistics():
    """Get statistics about websites and their client counts."""
    try:
        print(f"📊 GET WEBSITE STATISTICS ACCESSED")
        
        db = current_app.db
        websites = db.sync_get_all_websites()
        
        # Calculate statistics
        total_websites = len(websites)
        total_clients = sum(w.get('client_count', 0) for w in websites)
        
        # Find most popular website
        most_popular = None
        if websites:
            most_popular = max(websites, key=lambda w: w.get('client_count', 0))
        
        statistics = {
            'total_websites': total_websites,
            'total_clients': total_clients,
            'average_clients_per_website': round(total_clients / total_websites, 2) if total_websites > 0 else 0,
            'most_popular_website': most_popular
        }
        
        print(f"📈 Website statistics: {statistics}")
        
        return {
            'success': True,
            'statistics': statistics
        }, 200
        
    except Exception as e:
        print(f"💥 GET WEBSITE STATISTICS EXCEPTION: {str(e)}")
        logger.error(f"Error getting website statistics: {e}")
        return {
            'success': False,
            'message': 'An error occurred while getting website statistics'
        }, 500

def search_clients_by_name(search_term):
    """Search for clients by name pattern."""
    try:
        print(f"🔍 SEARCH CLIENTS BY NAME: {search_term}")
        
        if not search_term or not search_term.strip():
            return {
                'success': False,
                'message': 'Search term is required'
            }, 400
        
        search_term = search_term.strip().lower()
        
        # Get all Splashtop clients
        splashtop_clients = current_app.db.sync_get_all_splashtop_clients()
        
        # Filter clients by search term
        matching_clients = [
            client for client in splashtop_clients
            if search_term in client.get('name', '').lower()
        ]
        
        print(f"🎯 Found {len(matching_clients)} matching clients for '{search_term}'")
        
        return {
            'success': True,
            'clients': matching_clients,
            'search_term': search_term,
            'total_matches': len(matching_clients)
        }, 200
        
    except Exception as e:
        print(f"💥 SEARCH CLIENTS EXCEPTION: {str(e)}")
        logger.error(f"Error searching clients: {e}")
        return {
            'success': False,
            'message': 'An error occurred while searching clients'
        }, 500
