"""
Splashtop Operations for Discord Wash Bot Web Application.

This module handles all Splashtop-related operations including:
- Splashtop URL management
- Client Splashtop linkage
- Splashtop client retrieval and validation
"""

import sqlite3
import aiosqlite
import asyncio
import logging
from typing import Dict, List, Optional


class SplashtopOperations:
    """
    Splashtop database operations.
    
    Handles all Splashtop URL management, client linkage,
    and Splashtop-related data operations.
    """
    
    def __init__(self, db_path: str):
        """Initialize the Splashtop operations."""
        self.db_path = db_path
        self.logger = logging.getLogger(__name__)
    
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
        try:
            with sqlite3.connect(self.db_path) as db:
                db.row_factory = sqlite3.Row
                
                cursor = db.execute("""
                    SELECT 
                        TRIM(first_name || ' ' || last_name) as name,
                        splashtop_url
                    FROM client_master
                    WHERE splashtop_url IS NOT NULL AND splashtop_url != ''
                    ORDER BY name ASC
                """)
                
                rows = cursor.fetchall()
                
                # Convert to list of dictionaries
                clients = []
                for row in rows:
                    clients.append({
                        'name': row['name'],
                        'splashtop_url': row['splashtop_url']
                    })
                
                return clients
                
        except Exception as e:
            self.logger.error(f"Error getting all Splashtop clients: {e}")
            return []
    
    async def _find_splashtop_url(self, client_name: str, wash_list_clients: list = None) -> Optional[str]:
        """
        Find Splashtop URL for a client name with duplicate detection.
        
        Args:
            client_name: The client name to search for
            wash_list_clients: Optional list of clients in the current wash list for duplicate detection
            
        Returns:
            Splashtop URL if found, None otherwise
        """
        try:
            async with aiosqlite.connect(self.db_path) as db:
                db.row_factory = aiosqlite.Row
                
                # Search for exact match first
                cursor = await db.execute("""
                    SELECT splashtop_url 
                    FROM client_master 
                    WHERE TRIM(first_name || ' ' || last_name) = ? 
                    AND splashtop_url IS NOT NULL 
                    AND splashtop_url != ''
                """, (client_name.strip(),))
                
                result = await cursor.fetchone()
                
                if result:
                    splashtop_url = result['splashtop_url']
                    
                    # Check for duplicates in wash list if provided
                    if wash_list_clients:
                        duplicate_count = sum(1 for client in wash_list_clients 
                                            if client.get('splashtop_url') == splashtop_url)
                        if duplicate_count > 0:
                            self.logger.warning(f"Duplicate Splashtop URL detected for {client_name}: {splashtop_url}")
                    
                    return splashtop_url
                
                # If no exact match, try fuzzy matching
                cursor = await db.execute("""
                    SELECT TRIM(first_name || ' ' || last_name) as full_name, splashtop_url 
                    FROM client_master 
                    WHERE splashtop_url IS NOT NULL 
                    AND splashtop_url != ''
                """)
                
                all_clients = await cursor.fetchall()
                
                # Simple fuzzy matching - look for partial matches
                client_name_lower = client_name.strip().lower()
                for client in all_clients:
                    if client_name_lower in client['full_name'].lower() or client['full_name'].lower() in client_name_lower:
                        self.logger.info(f"Fuzzy match found for '{client_name}': '{client['full_name']}'")
                        return client['splashtop_url']
                
                self.logger.warning(f"No Splashtop URL found for client: {client_name}")
                return None
                
        except Exception as e:
            self.logger.error(f"Error finding Splashtop URL for {client_name}: {e}")
            return None
    
    def sync_find_splashtop_url(self, client_name: str, wash_list_clients: list = None) -> Optional[str]:
        """Find Splashtop URL for a client name with duplicate detection."""
        try:
            with sqlite3.connect(self.db_path) as db:
                db.row_factory = sqlite3.Row
                
                # First try exact match
                cursor = db.execute("""
                    SELECT splashtop_url 
                    FROM client_master 
                    WHERE TRIM(first_name || ' ' || last_name) = ? 
                    AND splashtop_url IS NOT NULL 
                    AND splashtop_url != ''
                """, (client_name.strip(),))
                
                row = cursor.fetchone()
                if row:
                    splashtop_url = row['splashtop_url']
                    
                    # Check for duplicates in wash list if provided
                    if wash_list_clients:
                        duplicate_count = sum(1 for client in wash_list_clients 
                                            if client.get('splashtop_url') == splashtop_url)
                        if duplicate_count > 0:
                            self.logger.warning(f"Duplicate Splashtop URL detected for {client_name}: {splashtop_url}")
                    
                    return splashtop_url
                
                # If no exact match, try fuzzy matching
                cursor = db.execute("""
                    SELECT TRIM(first_name || ' ' || last_name) as full_name, splashtop_url 
                    FROM client_master 
                    WHERE splashtop_url IS NOT NULL 
                    AND splashtop_url != ''
                """)
                
                all_clients = cursor.fetchall()
                
                # Simple fuzzy matching - look for partial matches
                client_name_lower = client_name.lower().strip()
                for row in all_clients:
                    full_name_lower = row['full_name'].lower().strip()
                    if client_name_lower in full_name_lower or full_name_lower in client_name_lower:
                        self.logger.info(f"Fuzzy match found for {client_name}: {row['full_name']} -> {row['splashtop_url']}")
                        return row['splashtop_url']
                
                return None
                
        except Exception as e:
            self.logger.error(f"Error finding Splashtop URL for {client_name}: {e}")
            return None
    
    def validate_splashtop_url(self, splashtop_url: str) -> Dict[str, any]:
        """Validate a Splashtop URL format."""
        if not splashtop_url or not splashtop_url.strip():
            return {
                "valid": False,
                "errors": ["Splashtop URL is required"]
            }
        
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
            return {
                "valid": False,
                "errors": ["Splashtop URL must be a valid URL format"]
            }
        
        return {
            "valid": True,
            "errors": []
        }
    
    def sync_get_splashtop_stats(self) -> Dict[str, any]:
        """Get statistics about Splashtop URLs in the database."""
        try:
            with sqlite3.connect(self.db_path) as db:
                cursor = db.cursor()
                
                # Total clients
                cursor.execute("SELECT COUNT(*) FROM client_master")
                total_clients = cursor.fetchone()[0]
                
                # Clients with Splashtop URLs
                cursor.execute("SELECT COUNT(*) FROM client_master WHERE splashtop_url IS NOT NULL AND splashtop_url != ''")
                splashtop_clients = cursor.fetchone()[0]
                
                # Clients without Splashtop URLs
                no_splashtop_clients = total_clients - splashtop_clients
                
                # Percentage with Splashtop
                splashtop_percentage = (splashtop_clients / total_clients * 100) if total_clients > 0 else 0
                
                return {
                    "success": True,
                    "total_clients": total_clients,
                    "splashtop_clients": splashtop_clients,
                    "no_splashtop_clients": no_splashtop_clients,
                    "splashtop_percentage": round(splashtop_percentage, 2)
                }
                
        except Exception as e:
            self.logger.error(f"Error getting Splashtop stats: {e}")
            return {
                "success": False,
                "error": "Database error occurred while retrieving Splashtop statistics"
            }
    
    def sync_update_splashtop_url(self, client_id: int, splashtop_url: str) -> Dict[str, any]:
        """Update a client's Splashtop URL with validation."""
        
        # Validate URL format
        validation = self.validate_splashtop_url(splashtop_url)
        if not validation["valid"]:
            return {
                "success": False,
                "errors": validation["errors"]
            }
        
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
                
                # Update Splashtop URL
                from datetime import datetime
                db.execute(
                    "UPDATE client_master SET splashtop_url = ?, updated_at = ? WHERE id = ?",
                    (splashtop_url.strip(), datetime.now().isoformat(), client_id)
                )
                db.commit()
                
                self.logger.info(f"Updated Splashtop URL for client {client[0]} {client[1]} (ID: {client_id})")
                
                return {
                    "success": True,
                    "message": f"Successfully updated Splashtop URL for '{client[0]} {client[1]}'"
                }
                
        except Exception as e:
            self.logger.error(f"Error updating Splashtop URL for client {client_id}: {e}")
            return {
                "success": False,
                "errors": ["Database error occurred while updating Splashtop URL"]
            }
    
    def sync_remove_splashtop_url(self, client_id: int) -> Dict[str, any]:
        """Remove a client's Splashtop URL."""
        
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
                
                # Remove Splashtop URL
                from datetime import datetime
                db.execute(
                    "UPDATE client_master SET splashtop_url = NULL, updated_at = ? WHERE id = ?",
                    (datetime.now().isoformat(), client_id)
                )
                db.commit()
                
                self.logger.info(f"Removed Splashtop URL for client {client[0]} {client[1]} (ID: {client_id})")
                
                return {
                    "success": True,
                    "message": f"Successfully removed Splashtop URL for '{client[0]} {client[1]}'"
                }
                
        except Exception as e:
            self.logger.error(f"Error removing Splashtop URL for client {client_id}: {e}")
            return {
                "success": False,
                "errors": ["Database error occurred while removing Splashtop URL"]
            }
