"""
Client Database Operations for Discord Wash Bot Web Application.

import sys
from pathlib import Path

# Add project root to Python path dynamically
project_root = Path(__file__).parent.parent.absolute()
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

This module handles all client master management operations including:
- Client CRUD operations
- Splashtop URL management
- Client validation and data integrity
- Website/client relationships
"""

import sys
import os
import asyncio
import sqlite3
import aiosqlite
import logging
from typing import List, Dict, Optional, Tuple
from datetime import datetime

# Import the main bot's database class
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
try:
    from database import Database
except ImportError:
    # Fallback for development environment
    import sys
    
    from database import Database

class ClientDatabase(Database):
    """
    Client-focused database operations.
    
    Handles all client master management, Splashtop operations,
    and client-related data integrity.
    """
    
    def __init__(self, db_path: str = None):
        """Initialize the client database."""
        if db_path is None:
            # Dynamic database path
            from pathlib import Path
            project_root = Path(__file__).parent.parent.absolute()
            db_path = str(project_root / "client_tracking.db")
        
        super().__init__(db_path)
        self.logger = logging.getLogger(__name__)
    
    # === CLIENT MASTER MANAGEMENT METHODS ===
    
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
                "error": "Validation failed",
                "details": validation["errors"]
            }
        
        try:
            with sqlite3.connect(self.db_path) as db:
                # Check for duplicate names
                cursor = db.execute("""
                    SELECT id FROM client_master 
                    WHERE LOWER(first_name) = LOWER(?) AND LOWER(last_name) = LOWER(?)
                """, (first_name.strip(), last_name.strip()))
                
                if cursor.fetchone():
                    return {
                        "success": False,
                        "error": "Duplicate client",
                        "details": [f"Client named {first_name} {last_name} already exists"]
                    }
                
                # Insert new client
                cursor = db.execute("""
                    INSERT INTO client_master (
                        first_name, last_name, splashtop_url, has_credit_card,
                        bank_name, credit_card_name, payment_due_day
                    ) VALUES (?, ?, ?, ?, ?, ?, ?)
                """, (
                    first_name.strip(),
                    last_name.strip(),
                    splashtop_url.strip() if splashtop_url else None,
                    1 if has_credit_card else 0,
                    bank_name.strip() if bank_name else None,
                    credit_card_name.strip() if credit_card_name else None,
                    payment_due_day if payment_due_day else None
                ))
                
                client_id = cursor.lastrowid
                db.commit()
                
                self.logger.info(f"Created new client ID {client_id}: {first_name} {last_name}")
                
                return {
                    "success": True,
                    "client_id": client_id,
                    "message": f"Client {first_name} {last_name} created successfully"
                }
                
        except sqlite3.Error as e:
            self.logger.error(f"Database error creating client: {e}")
            return {
                "success": False,
                "error": "Database error",
                "details": [str(e)]
            }
        except Exception as e:
            self.logger.error(f"Unexpected error creating client: {e}")
            return {
                "success": False,
                "error": "Internal server error",
                "details": ["An unexpected error occurred"]
            }
    
    def sync_create_clients(self, website_id: int, client_names: list) -> list:
        """Create multiple clients for a website (used by wash lists).
        
        This creates entries in the 'clients' table and links them to:
        1. The website via website_id
        2. The client_master entries for Splashtop URLs
        """
        try:
            created_client_ids = []
            
            # Get website name for logging
            with sqlite3.connect(self.db_path) as db:
                cursor = db.execute("SELECT name FROM websites WHERE id = ?", (website_id,))
                website_row = cursor.fetchone()
                website_name = website_row[0] if website_row else f"Website ID {website_id}"
            
            self.logger.info(f"Creating {len(client_names)} wash list clients for {website_name}")
            
            with sqlite3.connect(self.db_path) as db:
                for client_name in client_names:
                    if not client_name or not client_name.strip():
                        continue
                    
                    # Look up client in client_master to get Splashtop URL
                    cursor = db.execute("""
                        SELECT id, splashtop_url 
                        FROM client_master 
                        WHERE TRIM(first_name || ' ' || last_name) = ?
                    """, (client_name.strip(),))
                    
                    master_client = cursor.fetchone()
                    splashtop_computer_id = master_client[0] if master_client else None
                    
                    if master_client:
                        self.logger.info(f"Found client_master entry for {client_name}: ID {master_client[0]}, Splashtop: {master_client[1]}")
                    else:
                        self.logger.warning(f"No client_master entry found for {client_name}")
                    
                    # Insert into clients table (wash list clients) with proper linkage
                    cursor = db.execute("""
                        INSERT INTO clients (name, status, website_id, assigned_to, assigned_at, splashtop_computer_id)
                        VALUES (?, ?, ?, ?, ?, ?)
                    """, (
                        client_name.strip(),
                        'pending',  # Default status
                        website_id,  # Link to website
                        None,  # Not assigned yet
                        None,  # Not assigned yet
                        splashtop_computer_id  # Link to client_master for Splashtop
                    ))
                    
                    client_id = cursor.lastrowid
                    created_client_ids.append(client_id)
                    self.logger.info(f"Created wash list client {client_id}: {client_name} for website {website_name}")
                
                db.commit()
            
            self.logger.info(f"Successfully created {len(created_client_ids)} wash list clients for {website_name}")
            return created_client_ids
            
        except Exception as e:
            self.logger.error(f"Error creating wash list clients: {e}")
            return []
    
    def sync_update_client(self, client_id: int, first_name: str, last_name: str, 
                          splashtop_url: str = None, has_credit_card: bool = False,
                          bank_name: str = None, credit_card_name: str = None, 
                          payment_due_day: int = None) -> Dict[str, any]:
        """Update an existing client with comprehensive validation."""
        
        # Validate input data
        validation = self.validate_client_data(
            first_name, last_name, splashtop_url, has_credit_card,
            bank_name, credit_card_name, payment_due_day
        )
        
        if not validation["valid"]:
            return {
                "success": False,
                "error": "Validation failed",
                "details": validation["errors"]
            }
        
        try:
            with sqlite3.connect(self.db_path) as db:
                # Check if client exists
                cursor = db.execute("SELECT id FROM client_master WHERE id = ?", (client_id,))
                if not cursor.fetchone():
                    return {
                        "success": False,
                        "error": "Client not found",
                        "details": [f"Client with ID {client_id} does not exist"]
                    }
                
                # Check for duplicate names (excluding current client)
                cursor = db.execute("""
                    SELECT id FROM client_master 
                    WHERE LOWER(first_name) = LOWER(?) AND LOWER(last_name) = LOWER(?) AND id != ?
                """, (first_name.strip(), last_name.strip(), client_id))
                
                if cursor.fetchone():
                    return {
                        "success": False,
                        "error": "Duplicate client",
                        "details": [f"Another client named {first_name} {last_name} already exists"]
                    }
                
                # Update client
                db.execute("""
                    UPDATE client_master SET
                        first_name = ?, last_name = ?, splashtop_url = ?, 
                        has_credit_card = ?, bank_name = ?, credit_card_name = ?, payment_due_day = ?
                    WHERE id = ?
                """, (
                    first_name.strip(),
                    last_name.strip(),
                    splashtop_url.strip() if splashtop_url else None,
                    1 if has_credit_card else 0,
                    bank_name.strip() if bank_name else None,
                    credit_card_name.strip() if credit_card_name else None,
                    payment_due_day if payment_due_day else None,
                    client_id
                ))
                
                db.commit()
                
                self.logger.info(f"Updated client ID {client_id}: {first_name} {last_name}")
                
                return {
                    "success": True,
                    "message": f"Client {first_name} {last_name} updated successfully"
                }
                
        except sqlite3.Error as e:
            self.logger.error(f"Database error updating client {client_id}: {e}")
            return {
                "success": False,
                "error": "Database error",
                "details": [str(e)]
            }
        except Exception as e:
            self.logger.error(f"Unexpected error updating client {client_id}: {e}")
            return {
                "success": False,
                "error": "Internal server error",
                "details": ["An unexpected error occurred"]
            }
    
    def sync_delete_client(self, client_id: int) -> Dict[str, any]:
        """Delete a client with comprehensive error handling."""
        try:
            with sqlite3.connect(self.db_path) as db:
                # Check if client exists and get name for logging
                cursor = db.execute(
                    "SELECT first_name, last_name FROM client_master WHERE id = ?", 
                    (client_id,)
                )
                client = cursor.fetchone()
                
                if not client:
                    return {
                        "success": False,
                        "error": "Client not found",
                        "details": [f"Client with ID {client_id} does not exist"]
                    }
                
                first_name, last_name = client
                
                # Delete client
                cursor = db.execute("DELETE FROM client_master WHERE id = ?", (client_id,))
                
                if cursor.rowcount == 0:
                    return {
                        "success": False,
                        "error": "Delete failed",
                        "details": ["No rows were affected"]
                    }
                
                db.commit()
                
                self.logger.info(f"Deleted client ID {client_id}: {first_name} {last_name}")
                
                return {
                    "success": True,
                    "message": f"Client {first_name} {last_name} deleted successfully"
                }
                
        except sqlite3.Error as e:
            self.logger.error(f"Database error deleting client {client_id}: {e}")
            return {
                "success": False,
                "error": "Database error",
                "details": [str(e)]
            }
        except Exception as e:
            self.logger.error(f"Unexpected error deleting client {client_id}: {e}")
            return {
                "success": False,
                "error": "Internal server error",
                "details": ["An unexpected error occurred"]
            }
    
    def sync_get_all_clients(self) -> Dict[str, any]:
        """Get all clients with comprehensive error handling."""
        try:
            with sqlite3.connect(self.db_path) as db:
                db.row_factory = sqlite3.Row
                cursor = db.execute("""
                    SELECT 
                        id, first_name, last_name, splashtop_url, has_credit_card,
                        bank_name, credit_card_name, payment_due_day
                    FROM client_master 
                    ORDER BY first_name, last_name
                """)
                
                rows = cursor.fetchall()
                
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
                        'payment_due_day': row['payment_due_day']
                    })
                
                return {
                    "success": True,
                    "data": clients,
                    "count": len(clients)
                }
                
        except sqlite3.Error as e:
            self.logger.error(f"Database error getting all clients: {e}")
            return {
                "success": False,
                "error": "Database error",
                "details": [str(e)]
            }
        except Exception as e:
            self.logger.error(f"Unexpected error getting all clients: {e}")
            return {
                "success": False,
                "error": "Internal server error",
                "details": ["An unexpected error occurred"]
            }
    
    # === SPLASHTOP OPERATIONS ===
    
    async def get_all_splashtop_clients(self) -> List[Dict]:
        """Get all clients from the Splashtop mapping table in alphabetical order."""
        async with self.lock:
            try:
                async with aiosqlite.connect(self.db_path) as db:
                    db.row_factory = sqlite3.Row
                    
                    cursor = await db.execute("""
                        SELECT 
                            first_name,
                            last_name,
                            splashtop_url
                        FROM client_master
                        WHERE splashtop_url IS NOT NULL AND splashtop_url != ''
                        ORDER BY first_name, last_name ASC
                    """)
                    
                    rows = await cursor.fetchall()
                    
                    # Convert to list of dictionaries
                    clients = []
                    for row in rows:
                        clients.append({
                            'name': f"{row['first_name']} {row['last_name']}",
                            'first_name': row['first_name'],
                            'last_name': row['last_name'],
                            'splashtop_url': row['splashtop_url']
                        })
                    
                    return clients
                    
            except Exception as e:
                self.logger.error(f"Error getting Splashtop clients: {e}")
                return []
    
    async def get_all_splashtop_clients(self) -> List[Dict]:
        """Get all clients with Splashtop URLs in alphabetical order."""
        try:
            async with aiosqlite.connect(self.db_path) as db:
                db.row_factory = aiosqlite.Row
                
                cursor = await db.execute("""
                    SELECT 
                        TRIM(first_name || ' ' || last_name) as name,
                        splashtop_url
                    FROM client_master
                    WHERE splashtop_url IS NOT NULL AND splashtop_url != ''
                    ORDER BY name ASC
                """)
                
                rows = await cursor.fetchall()
                
                # Convert to list of dictionaries
                clients = []
                for row in rows:
                    clients.append({
                        'name': row['name'],
                        'splashtop_url': row['splashtop_url']
                    })
                
                return clients
                
        except Exception as e:
            self.logger.error(f"Error getting Splashtop clients: {e}")
            return []
    
    def sync_get_all_splashtop_clients(self) -> List[Dict]:
        """Synchronous version of get_all_splashtop_clients for Flask routes."""
        return asyncio.run(self.get_all_splashtop_clients())
    
    def sync_get_all_splashtop_urls(self) -> Dict[str, any]:
        """Get all Splashtop URLs with success/error handling for consistency."""
        try:
            splashtop_clients = self.sync_get_all_splashtop_clients()
            return {
                "success": True,
                "count": len(splashtop_clients),
                "data": splashtop_clients
            }
        except Exception as e:
            self.logger.error(f"Error getting Splashtop URLs: {e}")
            return {
                "success": False,
                "error": str(e),
                "count": 0,
                "data": []
            }
    
    def sync_find_splashtop_url(self, client_name: str, wash_list_clients: list = None):
        """Find Splashtop URL for a client name with duplicate detection."""
        return asyncio.run(self._find_splashtop_url(client_name, wash_list_clients))
    
    def sync_get_user_clients(self, username: str) -> Dict[str, List[Dict]]:
        """Get clients assigned to a specific user from wash lists, grouped by website."""
        try:
            with sqlite3.connect(self.db_path) as db:
                db.row_factory = sqlite3.Row
                
                # Get clients from wash lists (clients table) assigned to this user
                cursor = db.execute("""
                    SELECT 
                        c.id,
                        c.name,
                        c.status,
                        c.website_id,
                        c.assigned_to,
                        c.assigned_at,
                        c.splashtop_computer_id,
                        w.name as website_name,
                        cm.splashtop_url
                    FROM clients c
                    JOIN websites w ON c.website_id = w.id
                    LEFT JOIN client_master cm ON c.splashtop_computer_id = cm.id
                    WHERE c.assigned_to = ?
                    ORDER BY w.name, c.name
                """, (username,))
                
                rows = cursor.fetchall()
                
                # Group clients by website
                grouped = {}
                for row in rows:
                    website_name = row['website_name']
                    if website_name not in grouped:
                        grouped[website_name] = []
                    
                    client_data = {
                        'id': row['id'],
                        'name': row['name'],
                        'status': row['status'],
                        'website_id': row['website_id'],
                        'assigned_to': row['assigned_to'],
                        'assigned_at': row['assigned_at'],
                        'splashtop_computer_id': row['splashtop_computer_id'],
                        'splashtop_url': row['splashtop_url']
                    }
                    
                    grouped[website_name].append(client_data)
                
                self.logger.info(f"Found {len(rows)} clients assigned to user {username} across {len(grouped)} websites")
                return grouped
                
        except Exception as e:
            self.logger.error(f"Error getting user clients for {username}: {e}")
            return {}
    
    def sync_claim_client(self, client_id: int, username: str) -> Dict[str, any]:
        """Claim a client by assigning it to a user."""
        try:
            with sqlite3.connect(self.db_path) as db:
                # Check if client exists and is available
                cursor = db.execute(
                    "SELECT id, name, assigned_to FROM clients WHERE id = ?",
                    (client_id,)
                )
                client = cursor.fetchone()
                
                if not client:
                    return {
                        'success': False,
                        'message': f'Client with ID {client_id} not found'
                    }
                
                if client[2]:  # assigned_to is not None
                    return {
                        'success': False,
                        'message': f'Client "{client[1]}" is already assigned to {client[2]}'
                    }
                
                # Claim the client
                from datetime import datetime
                assigned_at = datetime.now().isoformat()
                
                db.execute(
                    "UPDATE clients SET assigned_to = ?, assigned_at = ? WHERE id = ?",
                    (username, assigned_at, client_id)
                )
                db.commit()
                
                self.logger.info(f"Client {client_id} ({client[1]}) claimed by user {username}")
                
                return {
                    'success': True,
                    'message': f'Successfully claimed client "{client[1]}"',
                    'client_id': client_id,
                    'client_name': client[1],
                    'assigned_to': username,
                    'assigned_at': assigned_at
                }
                
        except Exception as e:
            self.logger.error(f"Error claiming client {client_id} for user {username}: {e}")
            return {
                'success': False,
                'message': 'An error occurred while claiming the client'
            }
    
    def sync_get_available_clients_grouped(self) -> Dict[str, List[Dict]]:
        """Get available wash list clients grouped by website (not assigned to any user)."""
        try:
            with sqlite3.connect(self.db_path) as db:
                db.row_factory = sqlite3.Row
                
                # Get clients from wash lists (clients table) that are not assigned
                cursor = db.execute("""
                    SELECT 
                        c.id,
                        c.name,
                        c.status,
                        c.website_id,
                        c.assigned_to,
                        c.assigned_at,
                        c.splashtop_computer_id,
                        w.name as website_name,
                        cm.splashtop_url
                    FROM clients c
                    JOIN websites w ON c.website_id = w.id
                    LEFT JOIN client_master cm ON c.splashtop_computer_id = cm.id
                    WHERE c.assigned_to IS NULL
                    ORDER BY w.name, c.name
                """)
                
                rows = cursor.fetchall()
                
                # Group clients by website
                grouped = {}
                for row in rows:
                    website_name = row['website_name']
                    if website_name not in grouped:
                        grouped[website_name] = []
                    
                    client_data = {
                        'id': row['id'],
                        'name': row['name'],
                        'status': row['status'],
                        'website_id': row['website_id'],
                        'assigned_to': row['assigned_to'],
                        'assigned_at': row['assigned_at'],
                        'splashtop_computer_id': row['splashtop_computer_id'],
                        'splashtop_url': row['splashtop_url']
                    }
                    
                    grouped[website_name].append(client_data)
                
                self.logger.info(f"Found {len(rows)} available wash list clients across {len(grouped)} websites")
                return grouped
                
        except Exception as e:
            self.logger.error(f"Error getting available clients grouped: {e}")
            return {}
    
    async def _find_splashtop_url(self, client_name: str, wash_list_clients: list = None):
        """Find Splashtop URL for a client name with duplicate detection."""
        async with self.lock:
            try:
                async with aiosqlite.connect(self.db_path) as db:
                    db.row_factory = sqlite3.Row
                    
                    # Try exact match first
                    cursor = await db.execute(
                        "SELECT splashtop_url FROM client_master WHERE LOWER(client_name) = LOWER(?)",
                        (client_name,)
                    )
                    row = await cursor.fetchone()
                    
                    if row:
                        return row['splashtop_url']
                    
                    # Try partial matches if no exact match
                    cursor = await db.execute(
                        "SELECT client_name, splashtop_url FROM client_master WHERE LOWER(client_name) LIKE LOWER(?)",
                        (f'%{client_name}%',)
                    )
                    rows = await cursor.fetchall()
                    
                    if len(rows) == 1:
                        return rows[0]['splashtop_url']
                    elif len(rows) > 1:
                        # Multiple matches - log for manual review
                        matches = [row['client_name'] for row in rows]
                        self.logger.warning(f"Multiple Splashtop matches for '{client_name}': {matches}")
                        return None
                    
                    return None
                    
            except Exception as e:
                self.logger.error(f"Error finding Splashtop URL for {client_name}: {e}")
                return None
