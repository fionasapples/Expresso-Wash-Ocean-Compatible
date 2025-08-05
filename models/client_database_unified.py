"""
Unified Client Database for Discord Wash Bot Web Application.

import sys
from pathlib import Path

# Add project root to Python path dynamically
project_root = Path(__file__).parent.parent.absolute()
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

This module provides a unified interface to all client database operations
by combining the specialized operation modules:
- Client Master Operations (CRUD for client_master table)
- Splashtop Operations (Splashtop URL management)
- Wash List Client Operations (wash list workflow)
"""

import sys
import os
import sqlite3
import logging
from typing import List, Dict, Optional

# Import specialized operation modules
from .client_master_operations import ClientMasterOperations
from .splashtop_operations import SplashtopOperations
from .wash_list_client_operations import WashListClientOperations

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
    Unified client database operations.
    
    Combines all client-related database operations through
    specialized operation modules for better maintainability.
    """
    
    def __init__(self, db_path: str = None):
        """Initialize the unified client database."""
        if db_path is None:
            # Dynamic database path
            from pathlib import Path
            project_root = Path(__file__).parent.parent.absolute()
            db_path = str(project_root / "client_tracking.db")
        
        super().__init__(db_path)
        self.logger = logging.getLogger(__name__)
        
        # Initialize specialized operation modules
        self.client_master = ClientMasterOperations(db_path)
        self.splashtop = SplashtopOperations(db_path)
        self.wash_list_clients = WashListClientOperations(db_path)
    
    # === CLIENT MASTER OPERATIONS ===
    # Delegate to ClientMasterOperations module
    
    def validate_client_data(self, first_name: str, last_name: str, 
                           splashtop_url: str = None, has_credit_card: bool = False,
                           bank_name: str = None, credit_card_name: str = None, 
                           payment_due_day: int = None) -> Dict[str, any]:
        """Validate client data with comprehensive error checking."""
        return self.client_master.validate_client_data(
            first_name, last_name, splashtop_url, has_credit_card,
            bank_name, credit_card_name, payment_due_day
        )
    
    def sync_create_client(self, first_name: str, last_name: str, 
                          splashtop_url: str = None, has_credit_card: bool = False,
                          bank_name: str = None, credit_card_name: str = None, 
                          payment_due_day: int = None) -> Dict[str, any]:
        """Create a new client with comprehensive validation."""
        return self.client_master.sync_create_client(
            first_name, last_name, splashtop_url, has_credit_card,
            bank_name, credit_card_name, payment_due_day
        )
    
    def sync_update_client(self, client_id: int, first_name: str = None, 
                          last_name: str = None, splashtop_url: str = None,
                          has_credit_card: bool = None, bank_name: str = None,
                          credit_card_name: str = None, payment_due_day: int = None) -> Dict[str, any]:
        """Update an existing client with validation."""
        return self.client_master.sync_update_client(
            client_id, first_name, last_name, splashtop_url,
            has_credit_card, bank_name, credit_card_name, payment_due_day
        )
    
    def sync_delete_client(self, client_id: int) -> Dict[str, any]:
        """Delete a client with safety checks."""
        return self.client_master.sync_delete_client(client_id)
    
    def sync_get_all_clients(self) -> Dict[str, any]:
        """Get all clients from client_master table."""
        return self.client_master.sync_get_all_clients()
    
    # === SPLASHTOP OPERATIONS ===
    # Delegate to SplashtopOperations module
    
    async def get_all_splashtop_clients(self) -> List[Dict]:
        """Get all clients with Splashtop URLs in alphabetical order."""
        return await self.splashtop.get_all_splashtop_clients()
    
    def sync_get_all_splashtop_clients(self) -> List[Dict]:
        """Synchronous version of get_all_splashtop_clients for Flask routes."""
        return self.splashtop.sync_get_all_splashtop_clients()
    
    async def _find_splashtop_url(self, client_name: str, wash_list_clients: list = None) -> Optional[str]:
        """Find Splashtop URL for a client name with duplicate detection."""
        return await self.splashtop._find_splashtop_url(client_name, wash_list_clients)
    
    def sync_find_splashtop_url(self, client_name: str, wash_list_clients: list = None) -> Optional[str]:
        """Find Splashtop URL for a client name with duplicate detection."""
        return self.splashtop.sync_find_splashtop_url(client_name, wash_list_clients)
    
    def validate_splashtop_url(self, splashtop_url: str) -> Dict[str, any]:
        """Validate a Splashtop URL format."""
        return self.splashtop.validate_splashtop_url(splashtop_url)
    
    def sync_get_splashtop_stats(self) -> Dict[str, any]:
        """Get statistics about Splashtop URLs in the database."""
        return self.splashtop.sync_get_splashtop_stats()
    
    def sync_update_splashtop_url(self, client_id: int, splashtop_url: str) -> Dict[str, any]:
        """Update a client's Splashtop URL with validation."""
        return self.splashtop.sync_update_splashtop_url(client_id, splashtop_url)
    
    def sync_remove_splashtop_url(self, client_id: int) -> Dict[str, any]:
        """Remove a client's Splashtop URL."""
        return self.splashtop.sync_remove_splashtop_url(client_id)
    
    # === WASH LIST CLIENT OPERATIONS ===
    # Delegate to WashListClientOperations module
    
    def sync_create_clients(self, website_id: int, client_names: list) -> list:
        """Create multiple clients for a wash list, linking them to website and client_master."""
        return self.wash_list_clients.sync_create_clients(website_id, client_names)
    
    def sync_get_available_clients_grouped(self) -> Dict[str, List[Dict]]:
        """Get available wash list clients grouped by website (not assigned to any user)."""
        return self.wash_list_clients.sync_get_available_clients_grouped()
    
    def sync_get_user_clients(self, username: str) -> Dict[str, List[Dict]]:
        """Get clients assigned to a specific user from wash lists, grouped by website."""
        return self.wash_list_clients.sync_get_user_clients(username)
    
    def sync_claim_client(self, client_id: int, username: str) -> Dict[str, any]:
        """Claim a client by assigning it to a user."""
        return self.wash_list_clients.sync_claim_client(client_id, username)
    
    def sync_release_client(self, client_id: int, username: str) -> Dict[str, any]:
        """Release a client back to the available pool."""
        return self.wash_list_clients.sync_release_client(client_id, username)
    
    def sync_complete_client(self, client_id: int, username: str) -> Dict[str, any]:
        """Mark a client as complete and remove from workflow."""
        return self.wash_list_clients.sync_complete_client(client_id, username)
    
    def sync_get_client_status(self, client_id: int) -> Dict[str, any]:
        """Get the status of a specific client."""
        return self.wash_list_clients.sync_get_client_status(client_id)
    
    # === UTILITY METHODS ===
    
    def get_database_stats(self) -> Dict[str, any]:
        """Get comprehensive database statistics."""
        try:
            # Get client master stats
            client_master_stats = self.sync_get_all_clients()
            
            # Get Splashtop stats
            splashtop_stats = self.sync_get_splashtop_stats()
            
            # Get wash list stats
            available_clients = self.sync_get_available_clients_grouped()
            total_available = sum(len(clients) for clients in available_clients.values())
            
            return {
                "success": True,
                "client_master": {
                    "total_clients": client_master_stats.get("count", 0),
                    "success": client_master_stats.get("success", False)
                },
                "splashtop": splashtop_stats,
                "wash_lists": {
                    "available_clients": total_available,
                    "websites_with_clients": len(available_clients)
                }
            }
            
        except Exception as e:
            self.logger.error(f"Error getting database stats: {e}")
            return {
                "success": False,
                "error": "Failed to retrieve database statistics"
            }
    
    # === TIME TRACKING METHODS FOR TIME TOAD BOT ===
    # These methods provide compatibility with the Time Toad Discord bot
    
    def sync_get_employee_by_name(self, name: str) -> Dict[str, any]:
        """Get employee by name for Time Toad bot compatibility (case-insensitive)."""
        try:
            with sqlite3.connect(self.db_path) as db:
                db.row_factory = sqlite3.Row
                cursor = db.execute(
                    "SELECT * FROM employees WHERE LOWER(name) = LOWER(?)",
                    (name,)
                )
                row = cursor.fetchone()
                
                if row:
                    return dict(row)
                else:
                    return None
                    
        except Exception as e:
            self.logger.error(f"Error getting employee by name {name}: {e}")
            return None
    
    def sync_clock_in_employee(self, name: str, clock_in_time: str, source: str = 'discord') -> bool:
        """Clock in employee for Time Toad bot compatibility."""
        try:
            with sqlite3.connect(self.db_path) as db:
                # First, get or create employee by name (case-insensitive)
                cursor = db.execute(
                    "SELECT id FROM employees WHERE LOWER(name) = LOWER(?)",
                    (name,)
                )
                employee = cursor.fetchone()
                
                if not employee:
                    # Create employee if doesn't exist (preserve original case)
                    cursor = db.execute(
                        "INSERT INTO employees (name) VALUES (?)",
                        (name,)
                    )
                    employee_id = cursor.lastrowid
                else:
                    employee_id = employee[0]
                
                # Check if employee already has an open time entry
                cursor = db.execute(
                    "SELECT id FROM time_entries WHERE employee_id = ? AND clock_out_time IS NULL",
                    (employee_id,)
                )
                open_entry = cursor.fetchone()
                
                if open_entry:
                    # Employee is already clocked in, return False
                    self.logger.warning(f"Employee {name} is already clocked in")
                    return False
                
                # Insert time entry with correct column names
                cursor = db.execute(
                    "INSERT INTO time_entries (employee_id, clock_in_time, entry_source) VALUES (?, ?, ?)",
                    (employee_id, clock_in_time, source)
                )
                
                # Update employee's is_clocked_in status
                cursor = db.execute(
                    "UPDATE employees SET is_clocked_in = 1, current_clock_in_time = ? WHERE id = ?",
                    (clock_in_time, employee_id)
                )
                
                db.commit()
                return cursor.rowcount > 0
                
        except Exception as e:
            self.logger.error(f"Error clocking in employee {name}: {e}")
            return False
    
    def sync_clock_out_employee(self, name: str, clock_out_time: str) -> Dict[str, any]:
        """Clock out employee for Time Toad bot compatibility."""
        try:
            with sqlite3.connect(self.db_path) as db:
                # First, get employee ID by name (case-insensitive)
                cursor = db.execute(
                    "SELECT id FROM employees WHERE LOWER(name) = LOWER(?)",
                    (name,)
                )
                employee = cursor.fetchone()
                
                if not employee:
                    return {"success": False, "message": "Employee not found"}
                
                employee_id = employee[0]
                
                # Find the most recent open time entry for this employee
                cursor = db.execute(
                    "SELECT id, clock_in_time FROM time_entries WHERE employee_id = ? AND clock_out_time IS NULL ORDER BY clock_in_time DESC LIMIT 1",
                    (employee_id,)
                )
                entry = cursor.fetchone()
                
                if not entry:
                    return {"success": False, "message": "No open time entry found"}
                
                entry_id, clock_in_time = entry
                
                # Update with clock out time
                cursor = db.execute(
                    "UPDATE time_entries SET clock_out_time = ? WHERE id = ?",
                    (clock_out_time, entry_id)
                )
                
                # Update employee's is_clocked_in status
                cursor = db.execute(
                    "UPDATE employees SET is_clocked_in = 0, current_clock_in_time = NULL WHERE id = ?",
                    (employee_id,)
                )
                
                db.commit()
                
                if cursor.rowcount > 0:
                    # Calculate time worked with proper datetime parsing for Time Toad format
                    from datetime import datetime
                    try:
                        # Try Time Toad format first: 'YYYY-MM-DD HH:MM:SS'
                        clock_in_dt = datetime.strptime(clock_in_time, '%Y-%m-%d %H:%M:%S')
                        clock_out_dt = datetime.strptime(clock_out_time, '%Y-%m-%d %H:%M:%S')
                    except ValueError:
                        # Fallback to ISO format for other bots
                        clock_in_dt = datetime.fromisoformat(clock_in_time.replace('Z', '+00:00'))
                        clock_out_dt = datetime.fromisoformat(clock_out_time.replace('Z', '+00:00'))
                    seconds_worked = int((clock_out_dt - clock_in_dt).total_seconds())
                    
                    # Get employee's current pay period time
                    cursor = db.execute(
                        "SELECT pay_period_time_seconds FROM employees WHERE id = ?",
                        (employee_id,)
                    )
                    emp_data = cursor.fetchone()
                    pay_period_time_seconds = (emp_data[0] if emp_data else 0) + seconds_worked
                    
                    # Update employee's pay period time AND last_shift_seconds for reconcile compatibility
                    cursor = db.execute(
                        "UPDATE employees SET pay_period_time_seconds = ?, last_shift_seconds = ? WHERE id = ?",
                        (pay_period_time_seconds, seconds_worked, employee_id)
                    )
                    db.commit()
                    
                    return {
                        "success": True,
                        "message": "Clocked out successfully",
                        "entry_id": entry_id,
                        "clock_in_time": clock_in_time,
                        "clock_out_time": clock_out_time,
                        "seconds_worked": seconds_worked,
                        "pay_period_time_seconds": pay_period_time_seconds
                    }
                else:
                    return {"success": False, "message": "Failed to update time entry"}
                    
        except Exception as e:
            self.logger.error(f"Error clocking out employee {name}: {e}")
            return {"success": False, "message": "Database error"}
    
    def sync_reset_pay_period(self, name: str) -> bool:
        """Reset pay period for employee for Time Toad bot compatibility."""
        try:
            with sqlite3.connect(self.db_path) as db:
                # Get the most recent completed time entry to set as last_shift_seconds
                cursor = db.execute("""
                    SELECT total_seconds FROM time_entries 
                    WHERE employee_id = (SELECT id FROM employees WHERE LOWER(name) = LOWER(?))
                    AND clock_out_time IS NOT NULL 
                    AND total_seconds IS NOT NULL
                    ORDER BY clock_out_time DESC 
                    LIMIT 1
                """, (name,))
                
                recent_entry = cursor.fetchone()
                last_shift_seconds = recent_entry[0] if recent_entry else 0
                
                # Reset pay period time to 0 and update last_shift_seconds to most recent shift
                cursor = db.execute(
                    "UPDATE employees SET pay_period_time_seconds = 0, last_shift_seconds = ?, updated_at = CURRENT_TIMESTAMP WHERE LOWER(name) = LOWER(?)",
                    (last_shift_seconds, name)
                )
                db.commit()
                return cursor.rowcount > 0
                
        except Exception as e:
            self.logger.error(f"Error resetting pay period for {name}: {e}")
            return False
    
    def sync_reconcile_time(self, name: str, new_shift_seconds: int, new_pay_period_seconds: int) -> bool:
        """Reconcile time for employee - update last shift and pay period (EXACTLY like old main.py)."""
        try:
            with sqlite3.connect(self.db_path) as db:
                # Update employee's last_shift_seconds and pay_period_time_seconds
                cursor = db.execute(
                    "UPDATE employees SET last_shift_seconds = ?, pay_period_time_seconds = ?, updated_at = CURRENT_TIMESTAMP WHERE LOWER(name) = LOWER(?)",
                    (new_shift_seconds, new_pay_period_seconds, name)
                )
                db.commit()
                return cursor.rowcount > 0
                
        except Exception as e:
            self.logger.error(f"Error reconciling time for {name}: {e}")
            return False
