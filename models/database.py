"""
Unified Database Operations for Discord Wash Bot Web Application.

This module provides a unified interface to all database operations by combining
the specialized database modules:
- ClientDatabase: Client master management and Splashtop operations
- TimeDatabase: Employee time tracking and pay period management
- WebDatabase: Web app tables, user sessions, and authentication

This unified approach maintains clean separation of concerns while providing
a single import point for all database functionality.
"""

import sys
import os
import logging
import asyncio
from typing import List, Dict, Optional, Tuple

# Import specialized database modules
from .client_database_unified import ClientDatabase
from .time_database import TimeDatabase
from .web_database import WebDatabase

class WebAppDatabase(ClientDatabase, TimeDatabase, WebDatabase):
    """
    Unified database class combining all specialized database operations.
    
    This class inherits from ClientDatabase, TimeDatabase, and WebDatabase
    to provide a single interface for all database operations while maintaining
    clean separation of concerns through the specialized modules.
    """
    
    def __init__(self, db_path: str = None):
        """Initialize the unified web app database."""
        if db_path is None:
            # Dynamic database path
            from pathlib import Path
            project_root = Path(__file__).parent.parent.absolute()
            db_path = str(project_root / "client_tracking.db")
        
        # Initialize all parent classes with the same database path
        ClientDatabase.__init__(self, db_path)
        TimeDatabase.__init__(self, db_path)
        WebDatabase.__init__(self, db_path)
        
        self.logger = logging.getLogger(__name__)
        self.logger.info("Initialized unified WebAppDatabase with specialized modules")
    
    async def initialize_all_tables(self):
        """Initialize all database tables from all specialized modules."""
        # Initialize tables from all parent classes
        await self.setup_web_tables()  # From WebDatabase
        await self.setup_splashtop_tables()  # From WebDatabase
        
        self.logger.info("All database tables initialized successfully")
    
    def sync_initialize_all_tables(self):
        """Synchronous wrapper for initialize_all_tables."""
        return asyncio.run(self.initialize_all_tables())
    
    def get_database_info(self) -> Dict[str, str]:
        """Get information about the unified database structure."""
        return {
            "database_path": self.db_path,
            "modules": [
                "ClientDatabase - Client master management and Splashtop operations",
                "TimeDatabase - Employee time tracking and pay period management", 
                "WebDatabase - Web app tables, user sessions, and authentication"
            ],
            "architecture": "Multiple inheritance with specialized domain modules",
            "benefits": "Clean separation of concerns, maintainable code, single import point"
        }
