#!/usr/bin/env python3
"""
CLIENT_MASTER RESTRUCTURE MIGRATION - VERSION 2.6B
==================================================

Executive-level database migration to restructure client_master as the
single authoritative client registry with credit card support.

Author: Logan
Version: 2.6B
Date: 2025-08-03
"""

import sqlite3
import logging
import json
import os
from datetime import datetime
from typing import Dict, List, Tuple, Optional

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('migration_001.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class ClientMasterMigration:
    """Executive-level migration handler for client_master restructure."""
    
    def __init__(self, db_path: str = "client_tracking.db"):
        """Initialize migration with comprehensive error handling."""
        self.db_path = db_path
        self.backup_path = f"backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}.db"
        self.migration_log = []
        
    def log_action(self, action: str, status: str, details: str = ""):
        """Log migration actions with timestamp."""
        entry = {
            "timestamp": datetime.now().isoformat(),
            "action": action,
            "status": status,
            "details": details
        }
        self.migration_log.append(entry)
        logger.info(f"{action}: {status} - {details}")
    
    def create_backup(self) -> bool:
        """Create backup of existing database before migration."""
        try:
            if os.path.exists(self.db_path):
                import shutil
                shutil.copy2(self.db_path, self.backup_path)
                self.log_action("BACKUP", "SUCCESS", f"Created backup: {self.backup_path}")
                return True
            else:
                self.log_action("BACKUP", "SKIPPED", "No existing database found")
                return True
        except Exception as e:
            self.log_action("BACKUP", "FAILED", str(e))
            return False
    
    def get_existing_data(self) -> Tuple[List[Dict], List[Dict]]:
        """Extract existing data from client_master and clients tables."""
        client_master_data = []
        clients_data = []
        
        try:
            conn = sqlite3.connect(self.db_path)
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            
            # Get existing client_master data
            try:
                cursor.execute("SELECT * FROM client_master")
                client_master_data = [dict(row) for row in cursor.fetchall()]
                self.log_action("DATA_EXTRACT", "SUCCESS", f"Found {len(client_master_data)} client_master records")
            except sqlite3.OperationalError:
                self.log_action("DATA_EXTRACT", "INFO", "client_master table does not exist")
            
            # Get existing clients data
            try:
                cursor.execute("SELECT * FROM clients")
                clients_data = [dict(row) for row in cursor.fetchall()]
                self.log_action("DATA_EXTRACT", "SUCCESS", f"Found {len(clients_data)} clients records")
            except sqlite3.OperationalError:
                self.log_action("DATA_EXTRACT", "INFO", "clients table does not exist")
            
            conn.close()
            return client_master_data, clients_data
            
        except Exception as e:
            self.log_action("DATA_EXTRACT", "FAILED", str(e))
            return [], []
    
    def create_new_schema(self) -> bool:
        """Create the new client_master schema with comprehensive error handling."""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Drop existing client_master table if it exists
            cursor.execute("DROP TABLE IF EXISTS client_master_old")
            cursor.execute("ALTER TABLE client_master RENAME TO client_master_old")
            
            # Create new client_master table
            cursor.execute("""
                CREATE TABLE client_master (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    first_name TEXT NOT NULL,
                    last_name TEXT NOT NULL,
                    splashtop_url TEXT,
                    has_credit_card BOOLEAN DEFAULT 0,
                    bank_name TEXT,
                    credit_card_name TEXT,
                    payment_due_day INTEGER CHECK(payment_due_day >= 1 AND payment_due_day <= 31),
                    UNIQUE(first_name, last_name)
                )
            """)
            
            # Create index for performance
            cursor.execute("CREATE INDEX idx_client_name ON client_master(first_name, last_name)")
            cursor.execute("CREATE INDEX idx_splashtop ON client_master(splashtop_url)")
            cursor.execute("CREATE INDEX idx_credit_card ON client_master(has_credit_card)")
            
            conn.commit()
            conn.close()
            
            self.log_action("SCHEMA_CREATE", "SUCCESS", "New client_master schema created")
            return True
            
        except Exception as e:
            self.log_action("SCHEMA_CREATE", "FAILED", str(e))
            return False
    
    def migrate_data(self, old_data: List[Dict]) -> bool:
        """Migrate existing data to new schema with validation."""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            migrated_count = 0
            error_count = 0
            
            for record in old_data:
                try:
                    # Parse client name from old format
                    client_name = record.get('client_name', '')
                    name_parts = client_name.split(' ', 1)
                    
                    first_name = name_parts[0] if name_parts else 'Unknown'
                    last_name = name_parts[1] if len(name_parts) > 1 else 'Client'
                    
                    # Extract other fields
                    splashtop_url = record.get('splashtop_url', '')
                    
                    # Insert into new table
                    cursor.execute("""
                        INSERT OR IGNORE INTO client_master 
                        (first_name, last_name, splashtop_url, has_credit_card)
                        VALUES (?, ?, ?, 0)
                    """, (first_name, last_name, splashtop_url))
                    
                    migrated_count += 1
                    
                except Exception as e:
                    error_count += 1
                    self.log_action("DATA_MIGRATE", "ERROR", f"Failed to migrate record {record}: {e}")
            
            conn.commit()
            conn.close()
            
            self.log_action("DATA_MIGRATE", "SUCCESS", f"Migrated {migrated_count} records, {error_count} errors")
            return True
            
        except Exception as e:
            self.log_action("DATA_MIGRATE", "FAILED", str(e))
            return False
    
    def validate_migration(self) -> bool:
        """Validate the migration was successful."""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Check table exists
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='client_master'")
            if not cursor.fetchone():
                self.log_action("VALIDATION", "FAILED", "client_master table not found")
                return False
            
            # Check schema
            cursor.execute("PRAGMA table_info(client_master)")
            columns = [col[1] for col in cursor.fetchall()]
            required_columns = ['id', 'first_name', 'last_name', 'splashtop_url', 
                              'has_credit_card', 'bank_name', 'credit_card_name', 'payment_due_day']
            
            for col in required_columns:
                if col not in columns:
                    self.log_action("VALIDATION", "FAILED", f"Missing column: {col}")
                    return False
            
            # Check data integrity
            cursor.execute("SELECT COUNT(*) FROM client_master")
            count = cursor.fetchone()[0]
            
            conn.close()
            
            self.log_action("VALIDATION", "SUCCESS", f"Migration validated - {count} records in new table")
            return True
            
        except Exception as e:
            self.log_action("VALIDATION", "FAILED", str(e))
            return False
    
    def cleanup_old_tables(self) -> bool:
        """Clean up old tables after successful migration."""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute("DROP TABLE IF EXISTS client_master_old")
            cursor.execute("DROP TABLE IF EXISTS clients")  # Remove old clients table
            
            conn.commit()
            conn.close()
            
            self.log_action("CLEANUP", "SUCCESS", "Old tables removed")
            return True
            
        except Exception as e:
            self.log_action("CLEANUP", "FAILED", str(e))
            return False
    
    def save_migration_log(self):
        """Save migration log to file."""
        try:
            with open('migration_001_log.json', 'w') as f:
                json.dump(self.migration_log, f, indent=2)
            logger.info("Migration log saved to migration_001_log.json")
        except Exception as e:
            logger.error(f"Failed to save migration log: {e}")
    
    def run_migration(self) -> bool:
        """Execute the complete migration with comprehensive error handling."""
        logger.info("=== STARTING CLIENT_MASTER RESTRUCTURE MIGRATION ===")
        
        try:
            # Step 1: Create backup
            if not self.create_backup():
                logger.error("Backup failed - aborting migration")
                return False
            
            # Step 2: Extract existing data
            old_client_master, old_clients = self.get_existing_data()
            
            # Step 3: Create new schema
            if not self.create_new_schema():
                logger.error("Schema creation failed - aborting migration")
                return False
            
            # Step 4: Migrate data
            if old_client_master and not self.migrate_data(old_client_master):
                logger.error("Data migration failed - aborting migration")
                return False
            
            # Step 5: Validate migration
            if not self.validate_migration():
                logger.error("Migration validation failed - aborting migration")
                return False
            
            # Step 6: Cleanup old tables
            if not self.cleanup_old_tables():
                logger.warning("Cleanup failed but migration successful")
            
            self.log_action("MIGRATION", "COMPLETED", "Client_master restructure successful")
            logger.info("=== MIGRATION COMPLETED SUCCESSFULLY ===")
            return True
            
        except Exception as e:
            self.log_action("MIGRATION", "FAILED", str(e))
            logger.error(f"Migration failed with error: {e}")
            return False
        
        finally:
            self.save_migration_log()

def main():
    """Main execution function."""
    migration = ClientMasterMigration()
    success = migration.run_migration()
    
    if success:
        print("✅ Migration completed successfully!")
        print(f"📁 Backup created: {migration.backup_path}")
        print("📋 Check migration_001_log.json for detailed log")
    else:
        print("❌ Migration failed!")
        print("📋 Check migration_001.log for error details")
        print(f"🔄 Restore from backup: {migration.backup_path}")
    
    return success

if __name__ == "__main__":
    main()
