"""
Web Application Database Operations for Discord Wash Bot Web Application.

import sys
from pathlib import Path

# Add project root to Python path dynamically
project_root = Path(__file__).parent.parent.absolute()
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

This module handles all web-specific database operations including:
- User session management
- Web authentication tables
- Website/client relationships
- Web app specific table setup and management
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

class WebDatabase(Database):
    """
    Web application focused database operations.
    
    Handles all web-specific functionality including user sessions,
    authentication, and web app table management.
    """
    
    def __init__(self, db_path: str = None):
        """Initialize the web database."""
        if db_path is None:
            # Dynamic database path
            from pathlib import Path
            project_root = Path(__file__).parent.parent.absolute()
            db_path = str(project_root / "client_tracking.db")
        
        super().__init__(db_path)
        self.logger = logging.getLogger(__name__)
    
    # === WEB TABLE SETUP ===
    
    async def setup_web_tables(self):
        """Set up additional tables needed for the web application."""
        async with self.lock:
            async with aiosqlite.connect(self.db_path) as db:
                # Create users table for web app authentication
                await db.execute("""
                    CREATE TABLE IF NOT EXISTS web_users (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        discord_username TEXT NOT NULL UNIQUE,
                        display_name TEXT,
                        last_login TIMESTAMP,
                        session_token TEXT,
                        is_active BOOLEAN DEFAULT 1,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    )
                """)
                
                # Create websites table for client organization
                await db.execute("""
                    CREATE TABLE IF NOT EXISTS websites (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        name TEXT NOT NULL UNIQUE,
                        url TEXT,
                        description TEXT,
                        is_active BOOLEAN DEFAULT 1,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    )
                """)
                
                # Create employees table for time tracking
                await db.execute("""
                    CREATE TABLE IF NOT EXISTS employees (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        name TEXT NOT NULL UNIQUE,
                        discord_username TEXT,
                        is_clocked_in BOOLEAN DEFAULT 0,
                        current_clock_in_time TEXT,
                        last_shift_seconds INTEGER DEFAULT 0,
                        total_time_seconds INTEGER DEFAULT 0,
                        pay_period_time_seconds INTEGER DEFAULT 0,
                        hourly_rate REAL DEFAULT 0.0,
                        is_active BOOLEAN DEFAULT 1,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    )
                """)
                
                # Create time_entries table for detailed time tracking
                await db.execute("""
                    CREATE TABLE IF NOT EXISTS time_entries (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        employee_id INTEGER NOT NULL,
                        clock_in_time TEXT NOT NULL,
                        clock_out_time TEXT,
                        total_seconds INTEGER DEFAULT 0,
                        entry_source TEXT DEFAULT 'manual',
                        notes TEXT,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        FOREIGN KEY (employee_id) REFERENCES employees(id) ON DELETE CASCADE
                    )
                """)
                
                # Create pay_periods table for payroll management
                await db.execute("""
                    CREATE TABLE IF NOT EXISTS pay_periods (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        employee_id INTEGER NOT NULL,
                        start_date DATE NOT NULL,
                        end_date DATE NULL,
                        total_seconds INTEGER DEFAULT 0,
                        is_paid BOOLEAN DEFAULT 0,
                        paid_at TIMESTAMP NULL,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        FOREIGN KEY (employee_id) REFERENCES employees(id) ON DELETE CASCADE
                    )
                """)
                
                await db.commit()
    
    # === WEBSITE MANAGEMENT ===
    
    async def create_website(self, name: str, url: str = None, description: str = None) -> int:
        """Create a new website entry."""
        async with self.lock:
            async with aiosqlite.connect(self.db_path) as db:
                cursor = await db.execute(
                    "INSERT INTO websites (name) VALUES (?)",
                    (name,)
                )
                website_id = cursor.lastrowid
                await db.commit()
                return website_id
    
    async def get_or_create_website(self, name: str) -> int:
        """Get existing website or create new one if it doesn't exist."""
        # First try to get existing website
        existing_website = await self.get_website_by_name(name)
        if existing_website:
            return existing_website['id']
        
        # If doesn't exist, create new one
        try:
            return await self.create_website(name)
        except sqlite3.IntegrityError:
            # Handle race condition - another process might have created it
            existing_website = await self.get_website_by_name(name)
            if existing_website:
                return existing_website['id']
            raise  # Re-raise if still failing
    
    async def get_all_websites(self) -> list:
        """Get all websites."""
        async with self.lock:
            async with aiosqlite.connect(self.db_path) as db:
                db.row_factory = sqlite3.Row
                cursor = await db.execute(
                    "SELECT id, name, created_at FROM websites ORDER BY name"
                )
                rows = await cursor.fetchall()
                return [{
                    'id': row['id'],
                    'name': row['name'],
                    'url': '',  # Default empty since column doesn't exist
                    'description': '',  # Default empty since column doesn't exist
                    'is_active': 1,  # Default active since column doesn't exist
                    'created_at': row['created_at']
                } for row in rows]
    
    async def get_website_by_name(self, website_name: str) -> dict:
        """Get a website by name."""
        async with self.lock:
            try:
                async with aiosqlite.connect(self.db_path) as db:
                    db.row_factory = sqlite3.Row
                    cursor = await db.execute(
                        "SELECT id, name, created_at FROM websites WHERE LOWER(name) = LOWER(?)",
                        (website_name,)
                    )
                    row = await cursor.fetchone()
                    if row:
                        return {
                            'id': row['id'],
                            'name': row['name'],
                            'created_at': row['created_at']
                        }
                    return None
            except sqlite3.Error as e:
                self.logger.error(f"Database error getting website by name: {e}")
                return None
    
    # === USER SESSION MANAGEMENT ===
    
    async def create_or_update_user(self, discord_username: str, display_name: str = None) -> int:
        """Create or update a web user."""
        async with self.lock:
            async with aiosqlite.connect(self.db_path) as db:
                # Try to get existing user
                cursor = await db.execute(
                    "SELECT id FROM web_users WHERE discord_username = ?", 
                    (discord_username,)
                )
                row = await cursor.fetchone()
                
                if row:
                    # Update existing user
                    user_id = row[0]
                    await db.execute(
                        "UPDATE web_users SET display_name = ?, last_login = CURRENT_TIMESTAMP, updated_at = CURRENT_TIMESTAMP WHERE id = ?",
                        (display_name, user_id)
                    )
                else:
                    # Create new user
                    cursor = await db.execute(
                        "INSERT INTO web_users (discord_username, display_name, last_login) VALUES (?, ?, CURRENT_TIMESTAMP)",
                        (discord_username, display_name)
                    )
                    user_id = cursor.lastrowid
                
                await db.commit()
                return user_id
    
    async def update_user_session(self, discord_username: str, session_token: str) -> bool:
        """Update user session token."""
        async with self.lock:
            async with aiosqlite.connect(self.db_path) as db:
                try:
                    await db.execute(
                        "UPDATE web_users SET session_token = ?, last_login = CURRENT_TIMESTAMP, updated_at = CURRENT_TIMESTAMP WHERE discord_username = ?",
                        (session_token, discord_username)
                    )
                    await db.commit()
                    return True
                except sqlite3.Error as e:
                    self.logger.error(f"Database error updating user session: {e}")
                    return False
    
    async def validate_user_session(self, discord_username: str, session_token: str) -> bool:
        """Validate user session token."""
        async with self.lock:
            async with aiosqlite.connect(self.db_path) as db:
                try:
                    cursor = await db.execute(
                        "SELECT session_token FROM web_users WHERE discord_username = ? AND is_active = 1",
                        (discord_username,)
                    )
                    row = await cursor.fetchone()
                    
                    if row and row[0] == session_token:
                        return True
                    return False
                    
                except sqlite3.Error as e:
                    self.logger.error(f"Database error validating user session: {e}")
                    return False
    
    async def get_user_by_username(self, discord_username: str) -> Optional[Dict]:
        """Get user by Discord username."""
        async with self.lock:
            async with aiosqlite.connect(self.db_path) as db:
                try:
                    db.row_factory = sqlite3.Row
                    cursor = await db.execute(
                        "SELECT * FROM web_users WHERE discord_username = ? AND is_active = 1",
                        (discord_username,)
                    )
                    row = await cursor.fetchone()
                    
                    if row:
                        return {
                            'id': row['id'],
                            'discord_username': row['discord_username'],
                            'display_name': row['display_name'],
                            'last_login': row['last_login'],
                            'session_token': row['session_token'],
                            'is_active': row['is_active'],
                            'created_at': row['created_at'],
                            'updated_at': row['updated_at']
                        }
                    return None
                    
                except sqlite3.Error as e:
                    self.logger.error(f"Database error getting user by username: {e}")
                    return None
    
    # === SPLASHTOP TABLE SETUP ===
    
    async def setup_splashtop_tables(self):
        """Set up tables for automatic Splashtop assignment."""
        async with self.lock:
            try:
                async with aiosqlite.connect(self.db_path) as db:
                    # Client Splashtop mapping table
                    await db.execute("""
                        CREATE TABLE IF NOT EXISTS client_master (
                            id INTEGER PRIMARY KEY AUTOINCREMENT,
                            client_name TEXT NOT NULL,
                            splashtop_url TEXT NOT NULL,
                            first_name TEXT,
                            last_name TEXT,
                            has_credit_card BOOLEAN DEFAULT 0,
                            bank_name TEXT,
                            credit_card_name TEXT,
                            payment_due_day INTEGER,
                            is_active BOOLEAN DEFAULT 1,
                            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                        )
                    """)
                    
                    await db.commit()
                    return True
            except sqlite3.Error as e:
                logging.error(f"Database error setting up Splashtop tables: {e}")
                return False
    
    # === SYNCHRONOUS WRAPPERS FOR FLASK ===
    
    def sync_setup_web_tables(self):
        """Synchronous wrapper for setup_web_tables."""
        return asyncio.run(self.setup_web_tables())
    
    def sync_create_website(self, name: str, url: str = None, description: str = None) -> int:
        """Synchronous wrapper for create_website."""
        return asyncio.run(self.create_website(name, url, description))
    
    def sync_get_or_create_website(self, name: str) -> int:
        """Synchronous wrapper for get_or_create_website."""
        return asyncio.run(self.get_or_create_website(name))
    
    def sync_get_all_websites(self) -> list:
        """Synchronous wrapper for get_all_websites."""
        return asyncio.run(self.get_all_websites())
    
    def sync_get_website_by_name(self, website_name: str) -> dict:
        """Synchronous wrapper for get_website_by_name."""
        return asyncio.run(self.get_website_by_name(website_name))
    
    def sync_create_or_update_user(self, discord_username: str, display_name: str = None) -> int:
        """Synchronous wrapper for create_or_update_user."""
        return asyncio.run(self.create_or_update_user(discord_username, display_name))
    
    def sync_update_user_session(self, discord_username: str, session_token: str) -> bool:
        """Synchronous wrapper for update_user_session."""
        return asyncio.run(self.update_user_session(discord_username, session_token))
    
    def sync_validate_user_session(self, discord_username: str, session_token: str) -> bool:
        """Synchronous wrapper for validate_user_session."""
        return asyncio.run(self.validate_user_session(discord_username, session_token))
    
    def sync_get_user_by_username(self, discord_username: str) -> Optional[Dict]:
        """Synchronous wrapper for get_user_by_username."""
        return asyncio.run(self.get_user_by_username(discord_username))
    
    def sync_setup_splashtop_tables(self):
        """Synchronous wrapper for setup_splashtop_tables."""
        return asyncio.run(self.setup_splashtop_tables())
