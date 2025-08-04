"""
Wash List Routes Coordinator for the Discord Wash Bot Web Application.

Coordinates wash list functionality through specialized modules:
- wash_list_core: Core creation logic
- wash_list_data: Data management operations  
- wash_list_templates: Template system (Phase 2)
"""

from flask import Blueprint, jsonify
from routes.auth import login_required
from routes.wash_list_core import create_wash_list_logic
from routes.wash_list_data import get_websites_data, get_splashtop_clients_data, validate_website_data
from routes.wash_list_templates import get_wash_list_templates_data
import logging

wash_lists_bp = Blueprint('wash_lists', __name__)
logger = logging.getLogger(__name__)

@wash_lists_bp.route('/create', methods=['POST'])
@login_required
def create_wash_list():
    """Create a new wash list using modular core logic."""
    result, status_code = create_wash_list_logic()
    return jsonify(result), status_code

@wash_lists_bp.route('/get-websites', methods=['GET'])
@login_required
def get_websites():
    """Get all available websites using modular data logic."""
    result, status_code = get_websites_data()
    return jsonify(result), status_code

@wash_lists_bp.route('/splashtop-clients', methods=['GET'])
@login_required
def get_splashtop_clients():
    """Get all Splashtop clients using modular data logic."""
    result, status_code = get_splashtop_clients_data()
    return jsonify(result), status_code

@wash_lists_bp.route('/validate-website', methods=['POST'])
@login_required
def validate_website():
    """Validate if a website exists using modular data logic."""
    from flask import request
    data = request.get_json()
    website_name = data.get('website_name', '').strip() if data else ''
    
    result, status_code = validate_website_data(website_name)
    return jsonify(result), status_code

@wash_lists_bp.route('/templates', methods=['GET'])
@login_required
def get_wash_list_templates():
    """Get available wash list templates using modular template logic."""
    result, status_code = get_wash_list_templates_data()
    return jsonify(result), status_code
