"""
Client Management API - Authentication Module

Handles authentication and authorization for client management operations.
Provides decorators and utilities for secure API access.

Author: Logan
Version: 2.6B
Date: 2025-08-03
"""

from flask import jsonify, session
import logging
from functools import wraps
from typing import Dict, Any

# Configure logging
logger = logging.getLogger(__name__)

def require_admin(f):
    """Decorator to require admin authentication with comprehensive error handling."""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        try:
            username = session.get('username')
            logger.info(f"🔐 Authentication check - Session username: '{username}'")
            
            if not username:
                logger.warning("Unauthorized API access attempt - no session")
                return jsonify({
                    "success": False,
                    "error": "Authentication required",
                    "details": ["Please log in to access this resource"]
                }), 401
            
            logger.info(f"🔐 Comparing '{username.lower()}' with 'whenthepawn24'")
            if username.lower() != 'whenthepawn24':
                logger.warning(f"Unauthorized API access attempt by user: {username}")
                return jsonify({
                    "success": False,
                    "error": "Insufficient privileges",
                    "details": ["Admin access required"]
                }), 403
            
            logger.info(f"✅ Authentication successful for user: {username}")
            
            return f(*args, **kwargs)
            
        except Exception as e:
            logger.error(f"Authentication error in {f.__name__}: {e}")
            return jsonify({
                "success": False,
                "error": "Authentication error",
                "details": ["An error occurred during authentication"]
            }), 500
    
    return decorated_function

def check_admin_privileges() -> Dict[str, Any]:
    """Check if current user has admin privileges."""
    try:
        username = session.get('username')
        
        if not username:
            return {
                "authorized": False,
                "error": "Authentication required",
                "details": ["Please log in to access this resource"]
            }
        
        if username.lower() != 'whenthepawn24':
            return {
                "authorized": False,
                "error": "Insufficient privileges",
                "details": ["Admin access required"]
            }
        
        return {
            "authorized": True,
            "username": username
        }
        
    except Exception as e:
        logger.error(f"Error checking admin privileges: {e}")
        return {
            "authorized": False,
            "error": "Authentication error",
            "details": ["An error occurred during authentication"]
        }

def get_current_user() -> str:
    """Get the current authenticated user."""
    return session.get('username', '')

def is_authenticated() -> bool:
    """Check if user is authenticated."""
    return bool(session.get('username'))

def is_admin() -> bool:
    """Check if current user is admin."""
    username = session.get('username', '').lower()
    return username == 'whenthepawn24'
