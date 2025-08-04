"""
Dashboard routes for the Discord Wash Bot Web Application.

Handles the main dashboard views and navigation.
"""

from flask import Blueprint, render_template, session, redirect, url_for, current_app
from routes.auth import login_required
import logging

dashboard_bp = Blueprint('dashboard', __name__)
logger = logging.getLogger(__name__)

@dashboard_bp.route('/')
@login_required
def index():
    """Main dashboard page."""
    username = session.get('username')
    
    # Get user's current clients (returns list, convert to grouped dict)
    user_clients_list = current_app.db.sync_get_user_clients(username)
    user_clients = {'A': user_clients_list}  # Simple grouping for now
    
    # Get available clients (returns grouped dict)
    available_clients = current_app.db.sync_get_available_clients_grouped()
    
    # Count totals
    user_client_count = len(user_clients_list)
    available_client_count = sum(len(clients) for clients in available_clients.values())
    
    return render_template('dashboard/index.html',
                         user_clients=user_clients,
                         available_clients=available_clients,
                         user_client_count=user_client_count,
                         available_client_count=available_client_count)

@dashboard_bp.route('/available-clients')
@login_required
def available_clients():
    """View all available clients (Universal/Available list)."""
    available_clients = current_app.db.sync_get_available_clients_grouped()
    
    # Count total available clients
    total_count = sum(len(clients) for clients in available_clients.values())
    
    return render_template('dashboard/available-clients.html',
                         available_clients=available_clients,
                         total_count=total_count)

@dashboard_bp.route('/my-clients')
@login_required
def my_clients():
    """View user's assigned clients."""
    username = session.get('username')
    user_clients = current_app.db.sync_get_user_clients(username)
    
    # Count total user clients
    total_count = sum(len(clients) for clients in user_clients.values())
    
    return render_template('dashboard/my-clients.html',
                         user_clients=user_clients,
                         total_count=total_count)

@dashboard_bp.route('/wash-lists')
@login_required
def wash_lists():
    """View for creating new wash lists."""
    return render_template('dashboard/wash-lists.html')

@dashboard_bp.route('/database-management')
@login_required
def database_management():
    """Database management interface for Splashtop clients and websites."""
    return render_template('dashboard/database-management.html')


