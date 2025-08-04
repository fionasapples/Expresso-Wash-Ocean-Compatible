"""
User management for the Discord Wash Bot Web Application.

Handles user authentication, session management, and user-related database operations.
"""

import asyncio
import sqlite3
import aiosqlite
import secrets
import logging
import hashlib
from datetime import datetime, timedelta
from typing import Optional, Dict

class UserManager:
    """Manages user authentication and sessions for the web application."""
    
    def __init__(self, database):
        """
        Initialize the user manager.
        
        Args:
            database: WebAppDatabase instance
        """
        self.db = database
        self.logger = logging.getLogger(__name__)
    
    async def create_or_update_user(self, discord_username: str, display_name: str = None) -> bool:
        """
        Create a new user or update existing user's last login.
        
        Args:
            discord_username: Discord username
            display_name: Optional display name
            
        Returns:
            True if successful, False otherwise
        """
        async with self.db.lock:
            try:
                async with aiosqlite.connect(self.db.db_path) as db:
                    # Check if user exists
                    cursor = await db.execute(
                        "SELECT id FROM web_users WHERE discord_username = ?",
                        (discord_username,)
                    )
                    existing_user = await cursor.fetchone()
                    
                    if existing_user:
                        # Update existing user
                        await db.execute("""
                            UPDATE web_users 
                            SET last_login = CURRENT_TIMESTAMP,
                                display_name = COALESCE(?, display_name),
                                updated_at = CURRENT_TIMESTAMP
                            WHERE discord_username = ?
                        """, (display_name, discord_username))
                    else:
                        # Create new user
                        await db.execute("""
                            INSERT INTO web_users (discord_username, display_name, last_login)
                            VALUES (?, ?, CURRENT_TIMESTAMP)
                        """, (discord_username, display_name or discord_username))
                    
                    await db.commit()
                    return True
                    
            except Exception as e:
                self.logger.error(f"Error creating/updating user {discord_username}: {e}")
                return False
    
    async def authenticate_user(self, discord_username: str) -> Optional[Dict]:
        """
        Authenticate a user and return user information.
        
        Args:
            discord_username: Discord username to authenticate
            
        Returns:
            User dictionary if successful, None otherwise
        """
        # Validate username format
        if not self.is_valid_username(discord_username):
            return None
        
        # Create or update user
        success = await self.create_or_update_user(discord_username)
        if not success:
            return None
        
        # Get user information
        async with self.db.lock:
            try:
                async with aiosqlite.connect(self.db.db_path) as db:
                    db.row_factory = sqlite3.Row
                    cursor = await db.execute("""
                        SELECT id, discord_username, display_name, last_login, created_at
                        FROM web_users 
                        WHERE discord_username = ? AND is_active = 1
                    """, (discord_username,))
                    
                    row = await cursor.fetchone()
                    if row:
                        return dict(row)
                    return None
                    
            except Exception as e:
                self.logger.error(f"Error authenticating user {discord_username}: {e}")
                return None
    
    async def create_session(self, user_id: int) -> Optional[str]:
        """
        Create a new session for a user.
        
        Args:
            user_id: User ID
            
        Returns:
            Session token if successful, None otherwise
        """
        session_token = secrets.token_urlsafe(32)
        expires_at = datetime.now() + timedelta(hours=24)
        
        async with self.db.lock:
            try:
                async with aiosqlite.connect(self.db.db_path) as db:
                    await db.execute("""
                        INSERT INTO web_sessions (user_id, session_token, expires_at)
                        VALUES (?, ?, ?)
                    """, (user_id, session_token, expires_at))
                    
                    await db.commit()
                    return session_token
                    
            except Exception as e:
                self.logger.error(f"Error creating session for user {user_id}: {e}")
                return None
    
    async def validate_session(self, session_token: str) -> Optional[Dict]:
        """
        Validate a session token and return user information.
        
        Args:
            session_token: Session token to validate
            
        Returns:
            User dictionary if valid, None otherwise
        """
        async with self.db.lock:
            try:
                async with aiosqlite.connect(self.db.db_path) as db:
                    db.row_factory = sqlite3.Row
                    cursor = await db.execute("""
                        SELECT u.id, u.discord_username, u.display_name, s.expires_at
                        FROM web_users u
                        JOIN web_sessions s ON u.id = s.user_id
                        WHERE s.session_token = ? AND u.is_active = 1
                    """, (session_token,))
                    
                    row = await cursor.fetchone()
                    if row:
                        # Check if session is expired
                        expires_at = datetime.fromisoformat(row['expires_at'])
                        if expires_at > datetime.now():
                            return dict(row)
                        else:
                            # Clean up expired session
                            await db.execute("DELETE FROM web_sessions WHERE session_token = ?", (session_token,))
                            await db.commit()
                    
                    return None
                    
            except Exception as e:
                self.logger.error(f"Error validating session: {e}")
                return None
    
    async def logout_user(self, session_token: str) -> bool:
        """
        Log out a user by removing their session.
        
        Args:
            session_token: Session token to remove
            
        Returns:
            True if successful, False otherwise
        """
        async with self.db.lock:
            try:
                async with aiosqlite.connect(self.db.db_path) as db:
                    await db.execute("DELETE FROM web_sessions WHERE session_token = ?", (session_token,))
                    await db.commit()
                    return True
                    
            except Exception as e:
                self.logger.error(f"Error logging out user: {e}")
                return False
    
    def is_valid_username(self, username: str) -> bool:
        """
        Validate a Discord username format.
        
        Args:
            username: Username to validate
            
        Returns:
            True if valid, False otherwise
        """
        if not username or len(username) < 2 or len(username) > 32:
            return False
        
        # Allow alphanumeric characters, underscores, hyphens, and periods
        allowed_chars = set("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_-.")
        return all(c in allowed_chars for c in username)
    
    # Synchronous wrappers for Flask routes
    def sync_authenticate_user(self, discord_username: str) -> Optional[Dict]:
        """Synchronous version of authenticate_user for Flask routes."""
        return asyncio.run(self.authenticate_user(discord_username))
    
    def sync_create_session(self, user_id: int) -> Optional[str]:
        """Synchronous version of create_session for Flask routes."""
        return asyncio.run(self.create_session(user_id))
    
    def sync_validate_session(self, session_token: str) -> Optional[Dict]:
        """Synchronous version of validate_session for Flask routes."""
        return asyncio.run(self.validate_session(session_token))
    
    def sync_logout_user(self, session_token: str) -> bool:
        """Synchronous version of logout_user for Flask routes."""
        return asyncio.run(self.logout_user(session_token))
