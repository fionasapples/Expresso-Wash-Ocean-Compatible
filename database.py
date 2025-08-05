"""
Base Database Class for Discord Wash Bot.

This module provides the foundational database class that all specialized
database modules inherit from.
"""

import os
import sqlite3
import asyncio
import aiosqlite
import logging
from pathlib import Path
from typing import List, Dict, Optional, Tuple
from datetime import datetime

class Database:
    """
    Base database class providing core database functionality.
    
    This class provides the fundamental database operations and connection
    management that all specialized database modules inherit from.
    """
    
    def __init__(self, db_path: str = None):
        """Initialize the base database."""
        
        # Dynamic database path resolution
        if db_path:
            self.db_path = db_path
        else:
            # Use environment variable or fallback to project-relative path
            project_root = Path(__file__).parent.absolute()
            self.db_path = str(project_root / "client_master.db")
        
        # Ensure database directory exists
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
        
        # Initialize database connection
        self.connection = None
        self._lock = None  # Lazy initialization to avoid event loop issues
        
        # Set up logging
        self.logger = logging.getLogger(self.__class__.__name__)
    
    @property
    def lock(self):
        """Lazy initialization of async lock to avoid event loop issues."""
        if self._lock is None:
            import asyncio
            try:
                self._lock = asyncio.Lock()
            except RuntimeError:
                # If no event loop is running, create one
                loop = asyncio.new_event_loop()
                asyncio.set_event_loop(loop)
                self._lock = asyncio.Lock()
        return self._lock
    
    async def connect(self):
        """Establish database connection."""
        if not self.connection:
            self.connection = await aiosqlite.connect(self.db_path)
            self.connection.row_factory = aiosqlite.Row
    
    async def disconnect(self):
        """Close database connection."""
        if self.connection:
            await self.connection.close()
            self.connection = None
    
    async def execute_query(self, query: str, params: tuple = None):
        """Execute a database query."""
        await self.connect()
        async with self.lock:
            try:
                if params:
                    cursor = await self.connection.execute(query, params)
                else:
                    cursor = await self.connection.execute(query)
                await self.connection.commit()
                return cursor
            except Exception as e:
                self.logger.error(f"Database query error: {e}")
                raise
    
    async def fetch_all(self, query: str, params: tuple = None):
        """Fetch all results from a query."""
        cursor = await self.execute_query(query, params)
        results = await cursor.fetchall()
        await cursor.close()
        return results
    
    async def fetch_one(self, query: str, params: tuple = None):
        """Fetch one result from a query."""
        cursor = await self.execute_query(query, params)
        result = await cursor.fetchone()
        await cursor.close()
        return result
    
    def sync_execute_query(self, query: str, params: tuple = None):
        """Execute a synchronous database query."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                conn.row_factory = sqlite3.Row
                if params:
                    cursor = conn.execute(query, params)
                else:
                    cursor = conn.execute(query)
                conn.commit()
                return cursor
        except Exception as e:
            self.logger.error(f"Sync database query error: {e}")
            raise
    
    def sync_fetch_all(self, query: str, params: tuple = None):
        """Fetch all results from a synchronous query."""
        cursor = self.sync_execute_query(query, params)
        results = cursor.fetchall()
        cursor.close()
        return results
    
    def sync_fetch_one(self, query: str, params: tuple = None):
        """Fetch one result from a synchronous query."""
        cursor = self.sync_execute_query(query, params)
        result = cursor.fetchone()
        cursor.close()
        return result
