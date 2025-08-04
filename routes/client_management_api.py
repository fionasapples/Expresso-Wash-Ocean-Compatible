"""
Client Management API - Modular Coordinator

Clean, focused coordinator for client management operations.
Delegates to specialized modules for authentication, validation, core operations, and error handling.

Author: Logan
Version: 2.6B
Date: 2025-08-03
"""

from flask import Blueprint, request, jsonify
import logging
from routes.client_api_auth import require_admin
from routes.client_api_validation import (
    validate_request_data, 
    validate_client_id, 
    validate_website_name,
    validate_client_data
)
from routes.client_api_core import (
    get_all_clients_logic,
    get_client_by_id_logic,
    create_client_logic,
    update_client_logic,
    delete_client_logic,
    delete_client_list_logic,
    validate_client_data_logic
)
from routes.client_api_errors import (
    handle_not_found,
    handle_method_not_allowed,
    handle_internal_error,
    handle_validation_error
)

# Configure logging
logger = logging.getLogger(__name__)

# Create blueprint
client_management_bp = Blueprint('client_management', __name__)

# Register error handlers
client_management_bp.register_error_handler(404, handle_not_found)
client_management_bp.register_error_handler(405, handle_method_not_allowed)
client_management_bp.register_error_handler(500, handle_internal_error)

@client_management_bp.route('/', methods=['GET'])
@require_admin
def get_all_clients():
    """Get all clients with comprehensive error handling."""
    logger.info("📋 GET /api/clients - Fetching all clients")
    return get_all_clients_logic()

@client_management_bp.route('/<int:client_id>', methods=['GET'])
@require_admin
def get_client_by_id(client_id: int):
    """Get a specific client by ID with error handling."""
    logger.info(f"📋 GET /api/clients/{client_id} - Fetching client")
    
    # Validate client ID
    validation = validate_client_id(client_id)
    if not validation.get('valid'):
        return handle_validation_error(validation)
    
    return get_client_by_id_logic(validation['client_id'])

@client_management_bp.route('/', methods=['POST'])
@require_admin
def create_client():
    """Create a new client with comprehensive validation and error handling."""
    logger.info("📝 POST /api/clients - Creating new client")
    
    # Validate request data
    validation = validate_request_data(
        required_fields=['client_name', 'website_name'],
        optional_fields=['employee_name', 'status', 'splashtop_url', 'credit_card_info']
    )
    
    if not validation.get('valid'):
        return handle_validation_error(validation)
    
    # Validate client data
    client_validation = validate_client_data(validation['data'])
    if not client_validation.get('valid'):
        return handle_validation_error(client_validation)
    
    return create_client_logic(validation['data'])

@client_management_bp.route('/<int:client_id>', methods=['PUT'])
@require_admin
def update_client(client_id: int):
    """Update an existing client with comprehensive validation."""
    logger.info(f"📝 PUT /api/clients/{client_id} - Updating client")
    
    # Validate client ID
    id_validation = validate_client_id(client_id)
    if not id_validation.get('valid'):
        return handle_validation_error(id_validation)
    
    # Validate request data
    data_validation = validate_request_data(
        required_fields=[],  # No required fields for update
        optional_fields=['client_name', 'website_name', 'employee_name', 'status', 'splashtop_url', 'credit_card_info']
    )
    
    if not data_validation.get('valid'):
        return handle_validation_error(data_validation)
    
    # Validate client data
    client_validation = validate_client_data(data_validation['data'])
    if not client_validation.get('valid'):
        return handle_validation_error(client_validation)
    
    return update_client_logic(id_validation['client_id'], data_validation['data'])

@client_management_bp.route('/<int:client_id>', methods=['DELETE'])
@require_admin
def delete_client(client_id: int):
    """Delete a client with comprehensive error handling."""
    logger.info(f"🗑️ DELETE /api/clients/{client_id} - Deleting client")
    
    # Validate client ID
    validation = validate_client_id(client_id)
    if not validation.get('valid'):
        return handle_validation_error(validation)
    
    return delete_client_logic(validation['client_id'])

@client_management_bp.route('/validate', methods=['POST'])
@require_admin
def validate_client_data_endpoint():
    """Validate client data without creating a client."""
    logger.info("🔍 POST /api/clients/validate - Validating client data")
    
    # Validate request data
    validation = validate_request_data(
        required_fields=['client_name', 'website_name'],
        optional_fields=['employee_name', 'status', 'splashtop_url', 'credit_card_info']
    )
    
    if not validation.get('valid'):
        return handle_validation_error(validation)
    
    return validate_client_data_logic(validation['data'])

@client_management_bp.route('/delete-list', methods=['POST'])
@require_admin
def delete_client_list():
    """Delete all clients from a specific website (client list)."""
    logger.info("🗑️ POST /api/clients/delete-list - Deleting client list")
    
    # Validate request data
    validation = validate_request_data(
        required_fields=['website_name']
    )
    
    if not validation.get('valid'):
        return handle_validation_error(validation)
    
    # Validate website name
    website_validation = validate_website_name(validation['data']['website_name'])
    if not website_validation.get('valid'):
        return handle_validation_error(website_validation)
    
    return delete_client_list_logic(website_validation['website_name'])

# Health check endpoint
@client_management_bp.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint for client management API."""
    return jsonify({
        "success": True,
        "message": "Client Management API is healthy",
        "version": "2.6B",
        "modules": [
            "client_api_auth",
            "client_api_validation", 
            "client_api_core",
            "client_api_errors"
        ]
    }), 200
