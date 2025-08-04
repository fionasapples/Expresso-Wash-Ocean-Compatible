"""
Client Management API - Core Operations Module

Handles core CRUD operations and business logic for client management.
Provides clean, focused functions for client data operations.

Author: Logan
Version: 2.6B
Date: 2025-08-03
"""

from flask import current_app
import logging
from typing import Dict, Any, List, Optional, Tuple
import traceback
from routes.client_api_errors import handle_database_error, log_operation, format_client_response

# Configure logging
logger = logging.getLogger(__name__)

def get_all_clients_logic() -> Tuple[Dict[str, Any], int]:
    """Get all clients with comprehensive error handling."""
    try:
        logger.info("🔍 Fetching all clients from database")
        
        # Get clients from database
        clients = current_app.db.sync_get_all_clients()
        
        if clients is None:
            logger.warning("Database returned None for get_all_clients")
            return {
                "success": False,
                "error": "Database error",
                "details": ["Failed to retrieve clients from database"]
            }, 500
        
        # Format clients for response
        formatted_clients = []
        for client in clients:
            try:
                formatted_client = format_client_response(client)
                formatted_clients.append(formatted_client)
            except Exception as e:
                logger.warning(f"Error formatting client {client.get('id', 'unknown')}: {e}")
                continue
        
        log_operation("GET_ALL_CLIENTS", f"Retrieved {len(formatted_clients)} clients", True)
        
        logger.info(f"✅ Successfully retrieved {len(formatted_clients)} clients")
        return {
            "success": True,
            "data": formatted_clients,
            "count": len(formatted_clients)
        }, 200
        
    except Exception as e:
        log_operation("GET_ALL_CLIENTS", f"Error: {str(e)}", False)
        return handle_database_error(e, "get_all_clients")

def get_client_by_id_logic(client_id: int) -> Tuple[Dict[str, Any], int]:
    """Get a specific client by ID with error handling."""
    try:
        logger.info(f"🔍 Fetching client with ID: {client_id}")
        
        # Get client from database
        client = current_app.db.sync_get_client_by_id(client_id)
        
        if not client:
            logger.warning(f"Client not found with ID: {client_id}")
            log_operation("GET_CLIENT_BY_ID", f"Client {client_id} not found", False)
            return {
                "success": False,
                "error": "Client not found",
                "details": [f"No client found with ID: {client_id}"]
            }, 404
        
        # Format client for response
        formatted_client = format_client_response(client)
        
        log_operation("GET_CLIENT_BY_ID", f"Retrieved client {client_id}", True)
        
        logger.info(f"✅ Successfully retrieved client: {client_id}")
        return {
            "success": True,
            "data": formatted_client
        }, 200
        
    except Exception as e:
        log_operation("GET_CLIENT_BY_ID", f"Error for client {client_id}: {str(e)}", False)
        return handle_database_error(e, f"get_client_by_id({client_id})")

def create_client_logic(client_data: Dict[str, Any]) -> Tuple[Dict[str, Any], int]:
    """Create a new client with comprehensive validation and error handling."""
    try:
        logger.info(f"📝 Creating new client: {client_data.get('client_name', 'Unknown')}")
        
        # Create client in database
        result = current_app.db.sync_create_client(
            client_name=client_data['client_name'],
            website_name=client_data['website_name'],
            employee_name=client_data.get('employee_name'),
            status=client_data.get('status', 'available'),
            splashtop_url=client_data.get('splashtop_url'),
            credit_card_info=client_data.get('credit_card_info')
        )
        
        if not result or not result.get('success'):
            error_msg = result.get('error', 'Unknown error') if result else 'Database operation failed'
            logger.error(f"Failed to create client: {error_msg}")
            log_operation("CREATE_CLIENT", f"Failed: {error_msg}", False)
            return {
                "success": False,
                "error": "Client creation failed",
                "details": [error_msg]
            }, 500
        
        client_id = result.get('client_id')
        log_operation("CREATE_CLIENT", f"Created client {client_id} - {client_data['client_name']}", True)
        
        logger.info(f"✅ Successfully created client: {client_id}")
        return {
            "success": True,
            "message": "Client created successfully",
            "data": {
                "client_id": client_id,
                "client_name": client_data['client_name']
            }
        }, 201
        
    except Exception as e:
        log_operation("CREATE_CLIENT", f"Error: {str(e)}", False)
        return handle_database_error(e, "create_client")

def update_client_logic(client_id: int, client_data: Dict[str, Any]) -> Tuple[Dict[str, Any], int]:
    """Update an existing client with comprehensive validation."""
    try:
        logger.info(f"📝 Updating client: {client_id}")
        
        # Check if client exists first
        existing_client = current_app.db.sync_get_client_by_id(client_id)
        if not existing_client:
            logger.warning(f"Attempted to update non-existent client: {client_id}")
            log_operation("UPDATE_CLIENT", f"Client {client_id} not found", False)
            return {
                "success": False,
                "error": "Client not found",
                "details": [f"No client found with ID: {client_id}"]
            }, 404
        
        # Update client in database
        result = current_app.db.sync_update_client(
            client_id=client_id,
            client_name=client_data.get('client_name'),
            website_name=client_data.get('website_name'),
            employee_name=client_data.get('employee_name'),
            status=client_data.get('status'),
            splashtop_url=client_data.get('splashtop_url'),
            credit_card_info=client_data.get('credit_card_info')
        )
        
        if not result or not result.get('success'):
            error_msg = result.get('error', 'Unknown error') if result else 'Database operation failed'
            logger.error(f"Failed to update client {client_id}: {error_msg}")
            log_operation("UPDATE_CLIENT", f"Failed for client {client_id}: {error_msg}", False)
            return {
                "success": False,
                "error": "Client update failed",
                "details": [error_msg]
            }, 500
        
        log_operation("UPDATE_CLIENT", f"Updated client {client_id}", True)
        
        logger.info(f"✅ Successfully updated client: {client_id}")
        return {
            "success": True,
            "message": "Client updated successfully",
            "data": {
                "client_id": client_id
            }
        }, 200
        
    except Exception as e:
        log_operation("UPDATE_CLIENT", f"Error for client {client_id}: {str(e)}", False)
        return handle_database_error(e, f"update_client({client_id})")

def delete_client_logic(client_id: int) -> Tuple[Dict[str, Any], int]:
    """Delete a client with comprehensive error handling."""
    try:
        logger.info(f"🗑️ Deleting client: {client_id}")
        
        # Check if client exists first
        existing_client = current_app.db.sync_get_client_by_id(client_id)
        if not existing_client:
            logger.warning(f"Attempted to delete non-existent client: {client_id}")
            log_operation("DELETE_CLIENT", f"Client {client_id} not found", False)
            return {
                "success": False,
                "error": "Client not found",
                "details": [f"No client found with ID: {client_id}"]
            }, 404
        
        # Delete client from database
        result = current_app.db.sync_delete_client(client_id)
        
        if not result or not result.get('success'):
            error_msg = result.get('error', 'Unknown error') if result else 'Database operation failed'
            logger.error(f"Failed to delete client {client_id}: {error_msg}")
            log_operation("DELETE_CLIENT", f"Failed for client {client_id}: {error_msg}", False)
            return {
                "success": False,
                "error": "Client deletion failed",
                "details": [error_msg]
            }, 500
        
        log_operation("DELETE_CLIENT", f"Deleted client {client_id}", True)
        
        logger.info(f"✅ Successfully deleted client: {client_id}")
        return {
            "success": True,
            "message": "Client deleted successfully",
            "data": {
                "client_id": client_id
            }
        }, 200
        
    except Exception as e:
        log_operation("DELETE_CLIENT", f"Error for client {client_id}: {str(e)}", False)
        return handle_database_error(e, f"delete_client({client_id})")

def delete_client_list_logic(website_name: str) -> Tuple[Dict[str, Any], int]:
    """Delete all clients from a specific website (client list)."""
    try:
        logger.info(f"🗑️ Deleting all clients from website: {website_name}")
        
        # Get clients from this website first to count them
        clients_to_delete = current_app.db.sync_get_clients_by_website(website_name)
        
        if not clients_to_delete:
            logger.warning(f"No clients found for website: {website_name}")
            log_operation("DELETE_CLIENT_LIST", f"No clients found for {website_name}", False)
            return {
                "success": False,
                "error": "No clients found",
                "details": [f"No clients found for website: {website_name}"]
            }, 404
        
        client_count = len(clients_to_delete)
        
        # Delete all clients from this website
        result = current_app.db.sync_delete_clients_by_website(website_name)
        
        if not result or not result.get('success'):
            error_msg = result.get('error', 'Unknown error') if result else 'Database operation failed'
            logger.error(f"Failed to delete clients from {website_name}: {error_msg}")
            log_operation("DELETE_CLIENT_LIST", f"Failed for {website_name}: {error_msg}", False)
            return {
                "success": False,
                "error": "Client list deletion failed",
                "details": [error_msg]
            }, 500
        
        log_operation("DELETE_CLIENT_LIST", f"Deleted {client_count} clients from {website_name}", True)
        
        logger.info(f"✅ Successfully deleted {client_count} clients from: {website_name}")
        return {
            "success": True,
            "message": f"Successfully deleted {client_count} clients from {website_name}",
            "data": {
                "website_name": website_name,
                "deleted_count": client_count
            }
        }, 200
        
    except Exception as e:
        log_operation("DELETE_CLIENT_LIST", f"Error for {website_name}: {str(e)}", False)
        return handle_database_error(e, f"delete_client_list({website_name})")

def validate_client_data_logic(client_data: Dict[str, Any]) -> Tuple[Dict[str, Any], int]:
    """Validate client data without creating a client."""
    try:
        logger.info("🔍 Validating client data")
        
        # Import validation function
        from routes.client_api_validation import validate_client_data
        
        # Validate the data
        validation_result = validate_client_data(client_data)
        
        if not validation_result.get('valid'):
            log_operation("VALIDATE_CLIENT_DATA", "Validation failed", False)
            return {
                "success": False,
                "error": validation_result.get('error', 'Validation failed'),
                "details": validation_result.get('details', ['Invalid data provided'])
            }, 400
        
        log_operation("VALIDATE_CLIENT_DATA", "Validation successful", True)
        
        logger.info("✅ Client data validation successful")
        return {
            "success": True,
            "message": "Client data is valid",
            "data": validation_result.get('data')
        }, 200
        
    except Exception as e:
        log_operation("VALIDATE_CLIENT_DATA", f"Error: {str(e)}", False)
        return handle_database_error(e, "validate_client_data")
