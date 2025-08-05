"""
Time Tracking Database Operations for Discord Wash Bot Web Application.

import sys
from pathlib import Path

# Add project root to Python path dynamically
project_root = Path(__file__).parent.parent.absolute()
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

This module handles all employee time tracking operations including:
- Employee management (create, update, lookup)
- Clock in/out operations
- Time calculations and shift management
- Pay period tracking
- Time reporting and analytics
"""

import sys
import os
import asyncio
import sqlite3
import aiosqlite
import logging
from typing import List, Dict, Optional, Tuple
from datetime import datetime, timedelta

# Import the main bot's database class
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
try:
    from database import Database
except ImportError:
    # Fallback for development environment
    import sys
    
    from database import Database

class TimeDatabase(Database):
    """
    Time tracking focused database operations.
    
    Handles all employee time management, clock operations,
    and time-related analytics.
    """
    
    def __init__(self, db_path: str = None):
        """Initialize the time tracking database."""
        if db_path is None:
            # Dynamic database path
            from pathlib import Path
            project_root = Path(__file__).parent.parent.absolute()
            db_path = str(project_root / "client_tracking.db")
        
        super().__init__(db_path)
        self.logger = logging.getLogger(__name__)
    
    # === EMPLOYEE MANAGEMENT METHODS ===
    
    async def create_or_update_employee(self, name: str, discord_username: str = None) -> int:
        """Create a new employee or update existing one. Returns employee ID."""
        async with self.lock:
            async with aiosqlite.connect(self.db_path) as db:
                # Try to get existing employee
                cursor = await db.execute("SELECT id FROM employees WHERE name = ?", (name,))
                row = await cursor.fetchone()
                
                if row:
                    # Update existing employee
                    employee_id = row[0]
                    await db.execute(
                        "UPDATE employees SET discord_username = ?, updated_at = CURRENT_TIMESTAMP WHERE id = ?",
                        (discord_username, employee_id)
                    )
                else:
                    # Create new employee
                    cursor = await db.execute(
                        "INSERT INTO employees (name, discord_username) VALUES (?, ?)",
                        (name, discord_username)
                    )
                    employee_id = cursor.lastrowid
                
                await db.commit()
                return employee_id
    
    # === CLOCK IN/OUT OPERATIONS ===
    
    async def clock_in_employee(self, name: str, clock_in_time: str, source: str = 'discord') -> bool:
        """Clock in an employee."""
        async with self.lock:
            async with aiosqlite.connect(self.db_path) as db:
                try:
                    # Get or create employee
                    employee_id = await self.create_or_update_employee(name)
                    
                    # Check if already clocked in
                    cursor = await db.execute(
                        "SELECT is_clocked_in FROM employees WHERE id = ?", (employee_id,)
                    )
                    row = await cursor.fetchone()
                    if row and row[0]:  # Already clocked in
                        return False
                    
                    # Update employee status
                    await db.execute(
                        "UPDATE employees SET is_clocked_in = 1, current_clock_in_time = ?, updated_at = CURRENT_TIMESTAMP WHERE id = ?",
                        (clock_in_time, employee_id)
                    )
                    
                    # Create time entry
                    await db.execute(
                        "INSERT INTO time_entries (employee_id, clock_in_time, entry_source) VALUES (?, ?, ?)",
                        (employee_id, clock_in_time, source)
                    )
                    
                    await db.commit()
                    return True
                    
                except sqlite3.Error as e:
                    self.logger.error(f"Database error clocking in employee {name}: {e}")
                    return False
    
    async def clock_out_employee(self, name: str, clock_out_time: str) -> Optional[Dict]:
        """Clock out an employee. Returns shift data if successful."""
        async with self.lock:
            async with aiosqlite.connect(self.db_path) as db:
                try:
                    # Get employee
                    cursor = await db.execute(
                        "SELECT id, is_clocked_in, current_clock_in_time FROM employees WHERE name = ?", (name,)
                    )
                    row = await cursor.fetchone()
                    if not row or not row[1]:  # Not clocked in
                        return None
                    
                    employee_id, _, clock_in_time_str = row
                    
                    # Calculate time worked
                    from datetime import datetime
                    clock_in_time = datetime.fromisoformat(clock_in_time_str)
                    clock_out_time_dt = datetime.fromisoformat(clock_out_time)
                    seconds_worked = int((clock_out_time_dt - clock_in_time).total_seconds())
                    
                    # Update employee status
                    await db.execute(
                        "UPDATE employees SET is_clocked_in = 0, current_clock_in_time = NULL, last_shift_seconds = ?, total_time_seconds = total_time_seconds + ?, pay_period_time_seconds = pay_period_time_seconds + ?, updated_at = CURRENT_TIMESTAMP WHERE id = ?",
                        (seconds_worked, seconds_worked, seconds_worked, employee_id)
                    )
                    
                    # Update time entry
                    await db.execute(
                        "UPDATE time_entries SET clock_out_time = ?, total_seconds = ?, updated_at = CURRENT_TIMESTAMP WHERE employee_id = ? AND clock_out_time IS NULL ORDER BY id DESC LIMIT 1",
                        (clock_out_time, seconds_worked, employee_id)
                    )
                    
                    # Get updated totals
                    cursor = await db.execute(
                        "SELECT total_time_seconds, pay_period_time_seconds FROM employees WHERE id = ?", (employee_id,)
                    )
                    totals = await cursor.fetchone()
                    
                    await db.commit()
                    
                    return {
                        'employee_id': employee_id,
                        'shift_seconds': seconds_worked,
                        'total_seconds': totals[0] if totals else 0,
                        'pay_period_seconds': totals[1] if totals else 0,
                        'clock_in_time': clock_in_time_str,
                        'clock_out_time': clock_out_time
                    }
                    
                except sqlite3.Error as e:
                    self.logger.error(f"Database error clocking out employee {name}: {e}")
                    return None
    
    # === TIME REPORTING AND ANALYTICS ===
    
    async def get_employee_status(self, name: str) -> Optional[Dict]:
        """Get current status of an employee."""
        async with self.lock:
            async with aiosqlite.connect(self.db_path) as db:
                try:
                    db.row_factory = sqlite3.Row
                    cursor = await db.execute(
                        "SELECT * FROM employees WHERE name = ?", (name,)
                    )
                    row = await cursor.fetchone()
                    
                    if not row:
                        return None
                    
                    return {
                        'id': row['id'],
                        'name': row['name'],
                        'discord_username': row['discord_username'],
                        'is_clocked_in': bool(row['is_clocked_in']),
                        'current_clock_in_time': row['current_clock_in_time'],
                        'last_shift_seconds': row['last_shift_seconds'],
                        'total_time_seconds': row['total_time_seconds'],
                        'pay_period_time_seconds': row['pay_period_time_seconds'],
                        'created_at': row['created_at'],
                        'updated_at': row['updated_at']
                    }
                    
                except sqlite3.Error as e:
                    self.logger.error(f"Database error getting employee status for {name}: {e}")
                    return None
    
    async def get_all_employees(self) -> List[Dict]:
        """Get all employees with their current status."""
        async with self.lock:
            async with aiosqlite.connect(self.db_path) as db:
                try:
                    db.row_factory = sqlite3.Row
                    cursor = await db.execute(
                        "SELECT * FROM employees ORDER BY name"
                    )
                    rows = await cursor.fetchall()
                    
                    employees = []
                    for row in rows:
                        employees.append({
                            'id': row['id'],
                            'name': row['name'],
                            'discord_username': row['discord_username'],
                            'is_clocked_in': bool(row['is_clocked_in']),
                            'current_clock_in_time': row['current_clock_in_time'],
                            'last_shift_seconds': row['last_shift_seconds'],
                            'total_time_seconds': row['total_time_seconds'],
                            'pay_period_time_seconds': row['pay_period_time_seconds'],
                            'created_at': row['created_at'],
                            'updated_at': row['updated_at']
                        })
                    
                    return employees
                    
                except sqlite3.Error as e:
                    self.logger.error(f"Database error getting all employees: {e}")
                    return []
    
    async def get_time_entries(self, employee_id: int = None, start_date: str = None, end_date: str = None) -> List[Dict]:
        """Get time entries with optional filtering."""
        async with self.lock:
            async with aiosqlite.connect(self.db_path) as db:
                try:
                    db.row_factory = sqlite3.Row
                    
                    # Build query with optional filters
                    query = """
                        SELECT te.*, e.name as employee_name 
                        FROM time_entries te 
                        JOIN employees e ON te.employee_id = e.id 
                        WHERE 1=1
                    """
                    params = []
                    
                    if employee_id:
                        query += " AND te.employee_id = ?"
                        params.append(employee_id)
                    
                    if start_date:
                        query += " AND DATE(te.clock_in_time) >= ?"
                        params.append(start_date)
                    
                    if end_date:
                        query += " AND DATE(te.clock_in_time) <= ?"
                        params.append(end_date)
                    
                    query += " ORDER BY te.clock_in_time DESC"
                    
                    cursor = await db.execute(query, params)
                    rows = await cursor.fetchall()
                    
                    entries = []
                    for row in rows:
                        entries.append({
                            'id': row['id'],
                            'employee_id': row['employee_id'],
                            'employee_name': row['employee_name'],
                            'clock_in_time': row['clock_in_time'],
                            'clock_out_time': row['clock_out_time'],
                            'total_seconds': row['total_seconds'],
                            'entry_source': row['entry_source'],
                            'created_at': row['created_at'],
                            'updated_at': row['updated_at']
                        })
                    
                    return entries
                    
                except sqlite3.Error as e:
                    self.logger.error(f"Database error getting time entries: {e}")
                    return []
    
    # === PAY PERIOD MANAGEMENT ===
    
    async def start_pay_period(self, employee_id: int, start_date: str) -> int:
        """Start a new pay period for an employee."""
        async with self.lock:
            async with aiosqlite.connect(self.db_path) as db:
                try:
                    # Close any open pay periods
                    await db.execute(
                        "UPDATE pay_periods SET end_date = ?, updated_at = CURRENT_TIMESTAMP WHERE employee_id = ? AND end_date IS NULL",
                        (start_date, employee_id)
                    )
                    
                    # Create new pay period
                    cursor = await db.execute(
                        "INSERT INTO pay_periods (employee_id, start_date) VALUES (?, ?)",
                        (employee_id, start_date)
                    )
                    
                    pay_period_id = cursor.lastrowid
                    
                    # Reset employee pay period time
                    await db.execute(
                        "UPDATE employees SET pay_period_time_seconds = 0, updated_at = CURRENT_TIMESTAMP WHERE id = ?",
                        (employee_id,)
                    )
                    
                    await db.commit()
                    return pay_period_id
                    
                except sqlite3.Error as e:
                    self.logger.error(f"Database error starting pay period for employee {employee_id}: {e}")
                    return None
    
    async def end_pay_period(self, pay_period_id: int, end_date: str) -> bool:
        """End a pay period."""
        async with self.lock:
            async with aiosqlite.connect(self.db_path) as db:
                try:
                    # Get employee's current pay period time
                    cursor = await db.execute(
                        "SELECT e.pay_period_time_seconds FROM employees e JOIN pay_periods pp ON e.id = pp.employee_id WHERE pp.id = ?",
                        (pay_period_id,)
                    )
                    row = await cursor.fetchone()
                    
                    if not row:
                        return False
                    
                    total_seconds = row[0]
                    
                    # Update pay period
                    await db.execute(
                        "UPDATE pay_periods SET end_date = ?, total_seconds = ?, updated_at = CURRENT_TIMESTAMP WHERE id = ?",
                        (end_date, total_seconds, pay_period_id)
                    )
                    
                    await db.commit()
                    return True
                    
                except sqlite3.Error as e:
                    self.logger.error(f"Database error ending pay period {pay_period_id}: {e}")
                    return False
    
    # === UTILITY METHODS ===
    
    def format_time_duration(self, seconds: int) -> str:
        """Format seconds into human-readable duration."""
        if not seconds:
            return "0h 0m"
        
        hours = seconds // 3600
        minutes = (seconds % 3600) // 60
        
        if hours > 0:
            return f"{hours}h {minutes}m"
        else:
            return f"{minutes}m"
    
    def calculate_pay(self, seconds: int, hourly_rate: float) -> float:
        """Calculate pay based on time worked and hourly rate."""
        hours = seconds / 3600
        return round(hours * hourly_rate, 2)
    
    # === SYNCHRONOUS WRAPPERS FOR FLASK ===
    
    def sync_clock_in_employee(self, name: str, clock_in_time: str, source: str = 'web') -> bool:
        """Synchronous wrapper for clock_in_employee."""
        return asyncio.run(self.clock_in_employee(name, clock_in_time, source))
    
    def sync_clock_out_employee(self, name: str, clock_out_time: str) -> Optional[Dict]:
        """Synchronous wrapper for clock_out_employee."""
        return asyncio.run(self.clock_out_employee(name, clock_out_time))
    
    def sync_get_employee_status(self, name: str) -> Optional[Dict]:
        """Synchronous wrapper for get_employee_status."""
        return asyncio.run(self.get_employee_status(name))
    
    def sync_get_all_employees(self) -> List[Dict]:
        """Synchronous wrapper for get_all_employees."""
        return asyncio.run(self.get_all_employees())
    
    def sync_get_time_entries(self, employee_id: int = None, start_date: str = None, end_date: str = None) -> List[Dict]:
        """Synchronous wrapper for get_time_entries."""
        return asyncio.run(self.get_time_entries(employee_id, start_date, end_date))
