"""
Client Management API - Validation Module

Handles data validation, input sanitization, and integrity checks
for client management operations.

Author: Logan
Version: 2.6B
Date: 2025-08-03
"""

from flask import request, jsonify, current_app
import logging
from typing import Dict, Any, List, Optional
import re
import traceback

# Configure logging
logger = logging.getLogger(__name__)

def validate_request_data(required_fields: list, optional_fields: list = None) -> Dict[str, Any]:
    """Validate request data with comprehensive error checking."""
    try:
        if not request.is_json:
            return {
                "valid": False,
                "error": "Invalid content type",
                "details": ["Request must be JSON"]
            }
        
        data = request.get_json()
        if not data:
            return {
                "valid": False,
                "error": "No data provided",
                "details": ["Request body cannot be empty"]
            }
        
        # Check required fields
        missing_fields = []
        for field in required_fields:
            if field not in data or data[field] is None:
                missing_fields.append(field)
        
        if missing_fields:
            return {
                "valid": False,
                "error": "Missing required fields",
                "details": [f"Required fields: {', '.join(missing_fields)}"]
            }
        
        # Extract valid fields
        valid_data = {}
        all_fields = required_fields + (optional_fields or [])
        
        for field in all_fields:
            if field in data:
                valid_data[field] = data[field]
        
        return {
            "valid": True,
            "data": valid_data
        }
        
    except Exception as e:
        logger.error(f"Request validation error: {e}")
        return {
            "valid": False,
            "error": "Validation error",
            "details": ["An error occurred during request validation"]
        }

def validate_client_data(data: Dict[str, Any]) -> Dict[str, Any]:
    """Validate client data with comprehensive checks."""
    try:
        errors = []
        
        # Validate client name
        if 'client_name' in data:
            client_name = data['client_name']
            if not client_name or not isinstance(client_name, str):
                errors.append("Client name must be a non-empty string")
            elif len(client_name.strip()) < 2:
                errors.append("Client name must be at least 2 characters long")
            elif len(client_name.strip()) > 100:
                errors.append("Client name must be less than 100 characters")
        
        # Validate website name
        if 'website_name' in data:
            website_name = data['website_name']
            if not website_name or not isinstance(website_name, str):
                errors.append("Website name must be a non-empty string")
            elif len(website_name.strip()) < 2:
                errors.append("Website name must be at least 2 characters long")
            elif len(website_name.strip()) > 100:
                errors.append("Website name must be less than 100 characters")
        
        # Validate employee name
        if 'employee_name' in data:
            employee_name = data['employee_name']
            if employee_name is not None:  # Allow None for unassigned clients
                if not isinstance(employee_name, str):
                    errors.append("Employee name must be a string or null")
                elif len(employee_name.strip()) > 50:
                    errors.append("Employee name must be less than 50 characters")
        
        # Validate status
        if 'status' in data:
            status = data['status']
            valid_statuses = ['available', 'assigned', 'completed', 'on_hold']
            if status not in valid_statuses:
                errors.append(f"Status must be one of: {', '.join(valid_statuses)}")
        
        # Validate splashtop_url
        if 'splashtop_url' in data:
            splashtop_url = data['splashtop_url']
            if splashtop_url is not None:  # Allow None
                if not isinstance(splashtop_url, str):
                    errors.append("Splashtop URL must be a string or null")
                elif len(splashtop_url.strip()) > 500:
                    errors.append("Splashtop URL must be less than 500 characters")
                elif splashtop_url.strip() and not _is_valid_url(splashtop_url.strip()):
                    errors.append("Splashtop URL must be a valid URL format")
        
        # Validate credit_card_info
        if 'credit_card_info' in data:
            credit_card_info = data['credit_card_info']
            if credit_card_info is not None:  # Allow None
                if not isinstance(credit_card_info, str):
                    errors.append("Credit card info must be a string or null")
                elif len(credit_card_info.strip()) > 200:
                    errors.append("Credit card info must be less than 200 characters")
        
        if errors:
            return {
                "valid": False,
                "error": "Validation failed",
                "details": errors
            }
        
        return {
            "valid": True,
            "data": data
        }
        
    except Exception as e:
        logger.error(f"Client data validation error: {e}")
        return {
            "valid": False,
            "error": "Validation error",
            "details": ["An error occurred during client data validation"]
        }

def validate_client_id(client_id: Any) -> Dict[str, Any]:
    """Validate client ID parameter."""
    try:
        if client_id is None:
            return {
                "valid": False,
                "error": "Client ID required",
                "details": ["Client ID cannot be null"]
            }
        
        try:
            client_id_int = int(client_id)
            if client_id_int <= 0:
                return {
                    "valid": False,
                    "error": "Invalid client ID",
                    "details": ["Client ID must be a positive integer"]
                }
            
            return {
                "valid": True,
                "client_id": client_id_int
            }
            
        except (ValueError, TypeError):
            return {
                "valid": False,
                "error": "Invalid client ID format",
                "details": ["Client ID must be a valid integer"]
            }
            
    except Exception as e:
        logger.error(f"Client ID validation error: {e}")
        return {
            "valid": False,
            "error": "Validation error",
            "details": ["An error occurred during client ID validation"]
        }

def validate_website_name(website_name: Any) -> Dict[str, Any]:
    """Validate website name parameter."""
    try:
        if not website_name:
            return {
                "valid": False,
                "error": "Website name required",
                "details": ["Website name cannot be empty"]
            }
        
        if not isinstance(website_name, str):
            return {
                "valid": False,
                "error": "Invalid website name format",
                "details": ["Website name must be a string"]
            }
        
        website_name = website_name.strip()
        if len(website_name) < 2:
            return {
                "valid": False,
                "error": "Website name too short",
                "details": ["Website name must be at least 2 characters long"]
            }
        
        if len(website_name) > 100:
            return {
                "valid": False,
                "error": "Website name too long",
                "details": ["Website name must be less than 100 characters"]
            }
        
        return {
            "valid": True,
            "website_name": website_name
        }
        
    except Exception as e:
        logger.error(f"Website name validation error: {e}")
        return {
            "valid": False,
            "error": "Validation error",
            "details": ["An error occurred during website name validation"]
        }

def _is_valid_url(url: str) -> bool:
    """Check if URL format is valid."""
    try:
        # Basic URL pattern validation
        url_pattern = re.compile(
            r'^https?://'  # http:// or https://
            r'(?:(?:[A-Z0-9](?:[A-Z0-9-]{0,61}[A-Z0-9])?\.)+[A-Z]{2,6}\.?|'  # domain...
            r'localhost|'  # localhost...
            r'\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3})'  # ...or ip
            r'(?::\d+)?'  # optional port
            r'(?:/?|[/?]\S+)$', re.IGNORECASE)
        
        return bool(url_pattern.match(url))
        
    except Exception:
        return False

def sanitize_input(value: Any) -> Any:
    """Sanitize input value to prevent injection attacks."""
    try:
        if isinstance(value, str):
            # Remove potentially dangerous characters
            value = value.strip()
            # Remove null bytes
            value = value.replace('\x00', '')
            # Limit length for safety
            if len(value) > 1000:
                value = value[:1000]
        
        return value
        
    except Exception:
        return value
