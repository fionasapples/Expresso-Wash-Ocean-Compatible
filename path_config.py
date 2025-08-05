"""
Path Configuration Module
========================

Centralized, cross-platform path management for the Discord Wash Bot.
"""

import os
from pathlib import Path

class PathConfig:
    """Centralized path configuration for cross-platform compatibility."""
    
    def __init__(self):
        # Auto-detect project root
        self.project_root = Path(__file__).parent.absolute()
        
        # Core directories
        self.static_dir = self.project_root / "static"
        self.templates_dir = self.project_root / "templates"
        self.uploads_dir = self.static_dir / "uploads"
        self.models_dir = self.project_root / "models"
        self.routes_dir = self.project_root / "routes"
        
        # Database path (can be overridden by environment variable)
        self.database_path = self.project_root / os.getenv("DATABASE_PATH", "client_tracking.db")
        
        # Ensure critical directories exist
        self.uploads_dir.mkdir(parents=True, exist_ok=True)
        self.static_dir.mkdir(parents=True, exist_ok=True)
    
    def get_upload_folder(self):
        """Get upload folder path as string (for Flask compatibility)."""
        return str(self.uploads_dir)
    
    def get_database_path(self):
        """Get database path as string."""
        return str(self.database_path)
    
    def get_static_folder(self):
        """Get static folder path as string."""
        return str(self.static_dir)
    
    def get_templates_folder(self):
        """Get templates folder path as string."""
        return str(self.templates_dir)

# Global instance
paths = PathConfig()
