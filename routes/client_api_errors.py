"""
Client Management API - Error Handling Module

Handles error responses, logging, and standardized error formatting
for client management operations.

Author: Logan
Version: 2.6B
Date: 2025-08-03
"""

from flask import jsonify
import logging
import traceback
from typing import Dict, Any, Optional

# Configure logging
logger = logging.getLogger(__name__)

def handle_not_found(error):
    """Handle 404 errors for client management API."""
    logger.warning(f"404 error in client management API: {error}")
    return jsonify({
        "success": False,
        "error": "Resource not found",
        "details": ["The requested resource was not found"]
    }), 404

def handle_method_not_allowed(error):
    """Handle 405 errors for client management API."""
    logger.warning(f"405 error in client management API: {error}")
    return jsonify({
        "success": False,
        "error": "Method not allowed",
        "details": ["The requested method is not allowed for this resource"]
    }), 405

def handle_internal_error(error):
    """Handle 500 errors for client management API."""
    logger.error(f"500 error in client management API: {error}")
    logger.error(f"Traceback: {traceback.format_exc()}")
    return jsonify({
        "success": False,
        "error": "Internal server error",
        "details": ["An unexpected error occurred. Please try again later."]
    }), 500

def create_error_response(
    error_message: str, 
    details: Optional[list] = None, 
    status_code: int = 400
) -> tuple:
    """Create standardized error response."""
    try:
        response_data = {
            "success": False,
            "error": error_message,
            "details": details or ["An error occurred"]
        }
        
        logger.warning(f"Error response created: {error_message} (Status: {status_code})")
        
        return jsonify(response_data), status_code
        
    except Exception as e:
        logger.error(f"Error creating error response: {e}")
        return jsonify({
            "success": False,
            "error": "Internal error",
            "details": ["An unexpected error occurred"]
        }), 500

def create_success_response(
    data: Any = None, 
    message: str = "Operation successful",
    status_code: int = 200
) -> tuple:
    """Create standardized success response."""
    try:
        response_data = {
            "success": True,
            "message": message
        }
        
        if data is not None:
            response_data["data"] = data
        
        logger.info(f"Success response created: {message} (Status: {status_code})")
        
        return jsonify(response_data), status_code
        
    except Exception as e:
        logger.error(f"Error creating success response: {e}")
        return jsonify({
            "success": False,
            "error": "Response formatting error",
            "details": ["An error occurred while formatting the response"]
        }), 500

def handle_database_error(error: Exception, operation: str) -> tuple:
    """Handle database-related errors with appropriate logging and response."""
    try:
        error_message = str(error)
        logger.error(f"Database error during {operation}: {error_message}")
        logger.error(f"Traceback: {traceback.format_exc()}")
        
        # Check for specific database error types
        if "no such table" in error_message.lower():
            return create_error_response(
                "Database schema error",
                ["Required database table not found. Please contact administrator."],
                500
            )
        elif "database is locked" in error_message.lower():
            return create_error_response(
                "Database temporarily unavailable",
                ["Database is currently locked. Please try again in a moment."],
                503
            )
        elif "constraint" in error_message.lower():
            return create_error_response(
                "Data constraint violation",
                ["The operation violates database constraints. Please check your data."],
                400
            )
        else:
            return create_error_response(
                "Database operation failed",
                ["An error occurred while accessing the database. Please try again later."],
                500
            )
            
    except Exception as e:
        logger.error(f"Error in database error handler: {e}")
        return create_error_response(
            "Critical error",
            ["A critical error occurred. Please contact administrator."],
            500
        )

def handle_validation_error(validation_result: Dict[str, Any]) -> tuple:
    """Handle validation errors with standardized response."""
    try:
        error_message = validation_result.get("error", "Validation failed")
        details = validation_result.get("details", ["Invalid data provided"])
        
        logger.warning(f"Validation error: {error_message}")
        
        return create_error_response(error_message, details, 400)
        
    except Exception as e:
        logger.error(f"Error handling validation error: {e}")
        return create_error_response(
            "Validation error",
            ["An error occurred during data validation"],
            400
        )

def log_operation(operation: str, details: str = "", success: bool = True):
    """Log client management operations for audit trail."""
    try:
        log_level = logging.INFO if success else logging.WARNING
        status = "SUCCESS" if success else "FAILED"
        
        logger.log(log_level, f"CLIENT_MGMT_AUDIT: {operation} - {status} - {details}")
        
    except Exception as e:
        logger.error(f"Error logging operation: {e}")

def format_client_response(client_data: Dict[str, Any]) -> Dict[str, Any]:
    """Format client data for API response."""
    try:
        # Ensure all required fields are present
        formatted_client = {
            "id": client_data.get("id"),
            "client_name": client_data.get("client_name", ""),
            "website_name": client_data.get("website_name", ""),
            "employee_name": client_data.get("employee_name"),
            "status": client_data.get("status", "available"),
            "splashtop_url": client_data.get("splashtop_url"),
            "credit_card_info": client_data.get("credit_card_info"),
            "created_at": client_data.get("created_at"),
            "updated_at": client_data.get("updated_at")
        }
        
        return formatted_client
        
    except Exception as e:
        logger.error(f"Error formatting client response: {e}")
        return client_data  # Return original data if formatting fails
