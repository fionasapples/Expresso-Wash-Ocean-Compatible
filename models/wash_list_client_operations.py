"""
Wash List Client Operations for Discord Wash Bot Web Application.

This module handles all wash list client operations including:
- Wash list client creation and management
- Client claiming and assignment
- Available/assigned client retrieval
- Client workflow operations
"""

import sqlite3
import logging
from typing import Dict, List, Optional
from datetime import datetime


class WashListClientOperations:
    """
    Wash list client database operations.
    
    Handles all wash list client management, claiming,
    and workflow operations for the clients table.
    """
    
    def __init__(self, db_path: str):
        """Initialize the wash list client operations."""
        self.db_path = db_path
        self.logger = logging.getLogger(__name__)
    
    def sync_create_clients(self, website_id: int, client_names: list) -> list:
        """Create multiple clients for a wash list, linking them to website and client_master."""
        created_clients = []
        
        try:
            with sqlite3.connect(self.db_path) as db:
                self.logger.info(f"Creating {len(client_names)} clients for website_id {website_id}")
                
                for client_name in client_names:
                    self.logger.info(f"Processing client: '{client_name}'")
                    
                    # Look up client in client_master to get Splashtop linkage
                    cursor = db.execute(
                        "SELECT id, splashtop_url FROM client_master WHERE TRIM(first_name || ' ' || last_name) = ?",
                        (client_name.strip(),)
                    )
                    master_client = cursor.fetchone()
                    
                    if master_client:
                        splashtop_computer_id = master_client[0]
                        splashtop_url = master_client[1]
                        self.logger.info(f"Found client_master entry: ID {splashtop_computer_id}, Splashtop: {splashtop_url}")
                    else:
                        splashtop_computer_id = None
                        self.logger.warning(f"No client_master entry found for '{client_name}'")
                    
                    # Insert into clients table (wash list clients)
                    cursor = db.execute(
                        "INSERT INTO clients (name, status, website_id, assigned_to, assigned_at, splashtop_computer_id) VALUES (?, ?, ?, ?, ?, ?)",
                        (client_name.strip(), 'pending', website_id, None, None, splashtop_computer_id)
                    )
                    
                    client_id = cursor.lastrowid
                    created_clients.append({
                        'id': client_id,
                        'name': client_name.strip(),
                        'status': 'pending',
                        'website_id': website_id,
                        'splashtop_computer_id': splashtop_computer_id
                    })
                    
                    self.logger.info(f"Created wash list client: ID {client_id}, Name: '{client_name}', Splashtop ID: {splashtop_computer_id}")
                
                db.commit()
                self.logger.info(f"Successfully created {len(created_clients)} wash list clients")
                
        except Exception as e:
            self.logger.error(f"Error creating wash list clients: {e}")
            raise e
        
        return created_clients
    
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
    
    def sync_release_client(self, client_id: int, username: str) -> Dict[str, any]:
        """Release a client back to the available pool."""
        try:
            with sqlite3.connect(self.db_path) as db:
                # Check if client exists and is assigned to this user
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
                
                if not client[2]:  # assigned_to is None
                    return {
                        'success': False,
                        'message': f'Client "{client[1]}" is not currently assigned'
                    }
                
                if client[2] != username:
                    return {
                        'success': False,
                        'message': f'Client "{client[1]}" is assigned to {client[2]}, not {username}'
                    }
                
                # Release the client
                db.execute(
                    "UPDATE clients SET assigned_to = NULL, assigned_at = NULL WHERE id = ?",
                    (client_id,)
                )
                db.commit()
                
                self.logger.info(f"Client {client_id} ({client[1]}) released by user {username}")
                
                return {
                    'success': True,
                    'message': f'Successfully released client "{client[1]}"',
                    'client_id': client_id,
                    'client_name': client[1]
                }
                
        except Exception as e:
            self.logger.error(f"Error releasing client {client_id} for user {username}: {e}")
            return {
                'success': False,
                'message': 'An error occurred while releasing the client'
            }
    
    def sync_complete_client(self, client_id: int, username: str) -> Dict[str, any]:
        """Mark a client as complete and remove from workflow."""
        try:
            with sqlite3.connect(self.db_path) as db:
                # Check if client exists and is assigned to this user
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
                
                if client[2] != username:
                    return {
                        'success': False,
                        'message': f'Client "{client[1]}" is not assigned to {username}'
                    }
                
                # Complete the client (remove from workflow)
                db.execute("DELETE FROM clients WHERE id = ?", (client_id,))
                db.commit()
                
                self.logger.info(f"Client {client_id} ({client[1]}) completed by user {username}")
                
                return {
                    'success': True,
                    'message': f'Successfully completed client "{client[1]}"',
                    'client_id': client_id,
                    'client_name': client[1]
                }
                
        except Exception as e:
            self.logger.error(f"Error completing client {client_id} for user {username}: {e}")
            return {
                'success': False,
                'message': 'An error occurred while completing the client'
            }
    
    def sync_get_client_status(self, client_id: int) -> Dict[str, any]:
        """Get the status of a specific client."""
        try:
            with sqlite3.connect(self.db_path) as db:
                db.row_factory = sqlite3.Row
                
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
                    WHERE c.id = ?
                """, (client_id,))
                
                row = cursor.fetchone()
                
                if not row:
                    return {
                        'success': False,
                        'message': f'Client with ID {client_id} not found'
                    }
                
                client_data = {
                    'id': row['id'],
                    'name': row['name'],
                    'status': row['status'],
                    'website_id': row['website_id'],
                    'website_name': row['website_name'],
                    'assigned_to': row['assigned_to'],
                    'assigned_at': row['assigned_at'],
                    'splashtop_computer_id': row['splashtop_computer_id'],
                    'splashtop_url': row['splashtop_url']
                }
                
                return {
                    'success': True,
                    'client': client_data
                }
                
        except Exception as e:
            self.logger.error(f"Error getting client status for {client_id}: {e}")
            return {
                'success': False,
                'message': 'An error occurred while retrieving client status'
            }
