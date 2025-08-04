"""
Client Master Operations for Discord Wash Bot Web Application.

This module handles all client master management operations including:
- Client CRUD operations (create, read, update, delete)
- Client validation and data integrity
- Client master table management
"""

import sqlite3
import logging
from typing import Dict, List, Optional
from datetime import datetime


class ClientMasterOperations:
    """
    Client master database operations.
    
    Handles all client master management, validation,
    and CRUD operations for the client_master table.
    """
    
    def __init__(self, db_path: str):
        """Initialize the client master operations."""
        self.db_path = db_path
        self.logger = logging.getLogger(__name__)
    
    def validate_client_data(self, first_name: str, last_name: str, 
                           splashtop_url: str = None, has_credit_card: bool = False,
                           bank_name: str = None, credit_card_name: str = None, 
                           payment_due_day: int = None) -> Dict[str, any]:
        """Validate client data with comprehensive error checking."""
        errors = []
        warnings = []
        
        # Required field validation
        if not first_name or not first_name.strip():
            errors.append("First name is required")
        elif len(first_name.strip()) > 50:
            errors.append("First name must be 50 characters or less")
            
        if not last_name or not last_name.strip():
            errors.append("Last name is required")
        elif len(last_name.strip()) > 50:
            errors.append("Last name must be 50 characters or less")
        
        # Splashtop URL validation
        if splashtop_url and splashtop_url.strip():
            import re
            url_pattern = re.compile(
                r'^https?://'  # http:// or https://
                r'(?:(?:[A-Z0-9](?:[A-Z0-9-]{0,61}[A-Z0-9])?\.)+'  # domain...
                r'(?:[A-Z]{2,6}\.?|[A-Z0-9-]{2,}\.?)|'  # host...
                r'localhost|'  # localhost...
                r'\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3})'  # ...or ip
                r'(?::\d+)?'  # optional port
                r'(?:/?|[/?]\S+)$', re.IGNORECASE)
            
            if not url_pattern.match(splashtop_url.strip()):
                errors.append("Splashtop URL must be a valid URL format")
        
        # Credit card validation
        if has_credit_card:
            if not bank_name or not bank_name.strip():
                warnings.append("Bank name recommended when credit card is enabled")
            elif len(bank_name.strip()) > 100:
                errors.append("Bank name must be 100 characters or less")
                
            if not credit_card_name or not credit_card_name.strip():
                warnings.append("Credit card name recommended when credit card is enabled")
            elif len(credit_card_name.strip()) > 100:
                errors.append("Credit card name must be 100 characters or less")
        
        # Payment due day validation
        if payment_due_day is not None:
            if not isinstance(payment_due_day, int) or payment_due_day < 1 or payment_due_day > 31:
                errors.append("Payment due day must be between 1 and 31")
        
        return {
            "valid": len(errors) == 0,
            "errors": errors,
            "warnings": warnings
        }
    
    def sync_create_client(self, first_name: str, last_name: str, 
                          splashtop_url: str = None, has_credit_card: bool = False,
                          bank_name: str = None, credit_card_name: str = None, 
                          payment_due_day: int = None) -> Dict[str, any]:
        """Create a new client with comprehensive validation."""
        
        # Validate input data
        validation = self.validate_client_data(
            first_name, last_name, splashtop_url, has_credit_card,
            bank_name, credit_card_name, payment_due_day
        )
        
        if not validation["valid"]:
            return {
                "success": False,
                "errors": validation["errors"],
                "warnings": validation["warnings"]
            }
        
        try:
            with sqlite3.connect(self.db_path) as db:
                # Check for duplicates
                cursor = db.execute(
                    "SELECT id FROM client_master WHERE LOWER(TRIM(first_name)) = ? AND LOWER(TRIM(last_name)) = ?",
                    (first_name.strip().lower(), last_name.strip().lower())
                )
                
                if cursor.fetchone():
                    return {
                        "success": False,
                        "errors": [f"Client '{first_name.strip()} {last_name.strip()}' already exists"],
                        "warnings": validation["warnings"]
                    }
                
                # Create the client
                cursor = db.execute("""
                    INSERT INTO client_master 
                    (first_name, last_name, splashtop_url, has_credit_card, 
                     bank_name, credit_card_name, payment_due_day, created_at, updated_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    first_name.strip(), last_name.strip(), 
                    splashtop_url.strip() if splashtop_url else None,
                    has_credit_card, 
                    bank_name.strip() if bank_name else None,
                    credit_card_name.strip() if credit_card_name else None,
                    payment_due_day,
                    datetime.now().isoformat(),
                    datetime.now().isoformat()
                ))
                
                client_id = cursor.lastrowid
                db.commit()
                
                self.logger.info(f"Created client: {first_name} {last_name} (ID: {client_id})")
                
                return {
                    "success": True,
                    "client_id": client_id,
                    "message": f"Successfully created client '{first_name.strip()} {last_name.strip()}'",
                    "warnings": validation["warnings"]
                }
                
        except Exception as e:
            self.logger.error(f"Error creating client {first_name} {last_name}: {e}")
            return {
                "success": False,
                "errors": ["Database error occurred while creating client"],
                "warnings": validation["warnings"]
            }
    
    def sync_update_client(self, client_id: int, first_name: str = None, 
                          last_name: str = None, splashtop_url: str = None,
                          has_credit_card: bool = None, bank_name: str = None,
                          credit_card_name: str = None, payment_due_day: int = None) -> Dict[str, any]:
        """Update an existing client with validation."""
        
        try:
            with sqlite3.connect(self.db_path) as db:
                # Check if client exists
                cursor = db.execute("SELECT * FROM client_master WHERE id = ?", (client_id,))
                existing_client = cursor.fetchone()
                
                if not existing_client:
                    return {
                        "success": False,
                        "errors": [f"Client with ID {client_id} not found"]
                    }
                
                # Build update query dynamically
                update_fields = []
                update_values = []
                
                if first_name is not None:
                    update_fields.append("first_name = ?")
                    update_values.append(first_name.strip())
                
                if last_name is not None:
                    update_fields.append("last_name = ?")
                    update_values.append(last_name.strip())
                
                if splashtop_url is not None:
                    update_fields.append("splashtop_url = ?")
                    update_values.append(splashtop_url.strip() if splashtop_url else None)
                
                if has_credit_card is not None:
                    update_fields.append("has_credit_card = ?")
                    update_values.append(has_credit_card)
                
                if bank_name is not None:
                    update_fields.append("bank_name = ?")
                    update_values.append(bank_name.strip() if bank_name else None)
                
                if credit_card_name is not None:
                    update_fields.append("credit_card_name = ?")
                    update_values.append(credit_card_name.strip() if credit_card_name else None)
                
                if payment_due_day is not None:
                    update_fields.append("payment_due_day = ?")
                    update_values.append(payment_due_day)
                
                if not update_fields:
                    return {
                        "success": False,
                        "errors": ["No fields provided for update"]
                    }
                
                # Add updated_at timestamp
                update_fields.append("updated_at = ?")
                update_values.append(datetime.now().isoformat())
                
                # Add client_id for WHERE clause
                update_values.append(client_id)
                
                # Execute update
                query = f"UPDATE client_master SET {', '.join(update_fields)} WHERE id = ?"
                db.execute(query, update_values)
                db.commit()
                
                self.logger.info(f"Updated client ID {client_id}")
                
                return {
                    "success": True,
                    "message": f"Successfully updated client ID {client_id}"
                }
                
        except Exception as e:
            self.logger.error(f"Error updating client {client_id}: {e}")
            return {
                "success": False,
                "errors": ["Database error occurred while updating client"]
            }
    
    def sync_delete_client(self, client_id: int) -> Dict[str, any]:
        """Delete a client with safety checks."""
        
        try:
            with sqlite3.connect(self.db_path) as db:
                # Check if client exists
                cursor = db.execute("SELECT first_name, last_name FROM client_master WHERE id = ?", (client_id,))
                client = cursor.fetchone()
                
                if not client:
                    return {
                        "success": False,
                        "errors": [f"Client with ID {client_id} not found"]
                    }
                
                # Check if client is referenced in wash lists
                cursor = db.execute("SELECT COUNT(*) FROM clients WHERE splashtop_computer_id = ?", (client_id,))
                wash_list_count = cursor.fetchone()[0]
                
                if wash_list_count > 0:
                    return {
                        "success": False,
                        "errors": [f"Cannot delete client '{client[0]} {client[1]}' - referenced in {wash_list_count} wash list(s)"]
                    }
                
                # Delete the client
                db.execute("DELETE FROM client_master WHERE id = ?", (client_id,))
                db.commit()
                
                self.logger.info(f"Deleted client: {client[0]} {client[1]} (ID: {client_id})")
                
                return {
                    "success": True,
                    "message": f"Successfully deleted client '{client[0]} {client[1]}'"
                }
                
        except Exception as e:
            self.logger.error(f"Error deleting client {client_id}: {e}")
            return {
                "success": False,
                "errors": ["Database error occurred while deleting client"]
            }
    
    def sync_get_all_clients(self) -> Dict[str, any]:
        """Get all clients from client_master table."""
        
        try:
            with sqlite3.connect(self.db_path) as db:
                db.row_factory = sqlite3.Row
                
                cursor = db.execute("""
                    SELECT 
                        id, first_name, last_name, splashtop_url, 
                        has_credit_card, bank_name, credit_card_name, 
                        payment_due_day, created_at, updated_at
                    FROM client_master 
                    ORDER BY first_name, last_name
                """)
                
                rows = cursor.fetchall()
                
                # Convert to list of dictionaries
                clients = []
                for row in rows:
                    clients.append({
                        'id': row['id'],
                        'first_name': row['first_name'],
                        'last_name': row['last_name'],
                        'full_name': f"{row['first_name']} {row['last_name']}",
                        'splashtop_url': row['splashtop_url'],
                        'has_credit_card': bool(row['has_credit_card']),
                        'bank_name': row['bank_name'],
                        'credit_card_name': row['credit_card_name'],
                        'payment_due_day': row['payment_due_day'],
                        'created_at': row['created_at'],
                        'updated_at': row['updated_at']
                    })
                
                return {
                    "success": True,
                    "data": clients,
                    "count": len(clients)
                }
                
        except Exception as e:
            self.logger.error(f"Error getting all clients: {e}")
            return {
                "success": False,
                "error": "Database error occurred while retrieving clients",
                "data": []
            }
