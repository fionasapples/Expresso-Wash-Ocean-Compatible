"""
Configuration settings for Discord Wash Bot Web Application.

This file contains web app specific configuration settings.
"""

import os
from pathlib import Path

# Database Configuration - Dynamic database path
project_root = Path(__file__).parent.absolute()
DATABASE_PATH = str(project_root / "client_tracking.db")

# Flask Configuration
SECRET_KEY = 'discord-wash-bot-v2.6b-secure-key-2025'
DEBUG = True

# Session Configuration
PERMANENT_SESSION_LIFETIME = 3600  # 1 hour in seconds

# Admin Configuration
ADMIN_USERNAME = 'whenthepawn24'  # Fixed to match actual admin username

# Credit Card Client Configuration
CREDIT_CARD_REMINDER_DAYS = 7  # Send reminders 7 days before due date
