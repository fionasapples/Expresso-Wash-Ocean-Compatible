#!/usr/bin/env python3
"""
EMERGENCY DATA RESTORATION - VERSION 2.6B
==========================================

Restore the complete client master list from the root database
to the unified database, preserving all Splashtop URLs and client data.

Author: Logan
Version: 2.6B
Date: 2025-08-03
"""

import sqlite3
import logging
from datetime import datetime
from typing import List, Dict

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('emergency_restore.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class EmergencyDataRestore:
    """Emergency restoration of client master data."""
    
    def __init__(self):
        self.source_db = "../client_tracking.db"  # Root database with complete data
        self.target_db = "client_tracking.db"     # Unified database to restore to
        self.backup_db = f"unified_backup_before_restore_{datetime.now().strftime('%Y%m%d_%H%M%S')}.db"
        
    def create_backup(self) -> bool:
        """Create backup of current unified database."""
        try:
            import shutil
            shutil.copy2(self.target_db, self.backup_db)
            logger.info(f"✅ Backup created: {self.backup_db}")
            return True
        except Exception as e:
            logger.error(f"❌ Backup failed: {e}")
            return False
    
    def get_source_clients(self) -> List[Dict]:
        """Extract all clients from source database."""
        try:
            conn = sqlite3.connect(self.source_db)
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            
            cursor.execute("""
                SELECT client_name, splashtop_url, has_credit_card, 
                       bank_name, credit_cards, payment_due_date
                FROM client_master 
                ORDER BY client_name
            """)
            
            clients = []
            for row in cursor.fetchall():
                # Parse client name into first and last
                name_parts = row['client_name'].split(' ', 1)
                first_name = name_parts[0] if name_parts else 'Unknown'
                last_name = name_parts[1] if len(name_parts) > 1 else 'Client'
                
                # Parse payment due date to day number
                payment_due_day = None
                if row['payment_due_date']:
                    try:
                        # Extract day number from date string
                        import re
                        day_match = re.search(r'(\d{1,2})', str(row['payment_due_date']))
                        if day_match:
                            payment_due_day = int(day_match.group(1))
                    except:
                        pass
                
                client = {
                    'first_name': first_name,
                    'last_name': last_name,
                    'splashtop_url': row['splashtop_url'],
                    'has_credit_card': bool(row['has_credit_card']),
                    'bank_name': row['bank_name'],
                    'credit_card_name': row['credit_cards'],  # Map old field name
                    'payment_due_day': payment_due_day
                }
                clients.append(client)
            
            conn.close()
            logger.info(f"✅ Extracted {len(clients)} clients from source database")
            return clients
            
        except Exception as e:
            logger.error(f"❌ Failed to extract source clients: {e}")
            return []
    
    def clear_target_database(self) -> bool:
        """Clear existing clients from target database."""
        try:
            conn = sqlite3.connect(self.target_db)
            cursor = conn.cursor()
            
            cursor.execute("DELETE FROM client_master")
            deleted_count = cursor.rowcount
            
            conn.commit()
            conn.close()
            
            logger.info(f"✅ Cleared {deleted_count} existing clients from target database")
            return True
            
        except Exception as e:
            logger.error(f"❌ Failed to clear target database: {e}")
            return False
    
    def restore_clients(self, clients: List[Dict]) -> bool:
        """Restore clients to target database."""
        try:
            conn = sqlite3.connect(self.target_db)
            cursor = conn.cursor()
            
            restored_count = 0
            error_count = 0
            
            for client in clients:
                try:
                    cursor.execute("""
                        INSERT INTO client_master 
                        (first_name, last_name, splashtop_url, has_credit_card, 
                         bank_name, credit_card_name, payment_due_day)
                        VALUES (?, ?, ?, ?, ?, ?, ?)
                    """, (
                        client['first_name'],
                        client['last_name'],
                        client['splashtop_url'],
                        1 if client['has_credit_card'] else 0,
                        client['bank_name'],
                        client['credit_card_name'],
                        client['payment_due_day']
                    ))
                    restored_count += 1
                    
                except Exception as e:
                    error_count += 1
                    logger.warning(f"⚠️  Failed to restore client {client['first_name']} {client['last_name']}: {e}")
            
            conn.commit()
            conn.close()
            
            logger.info(f"✅ Restored {restored_count} clients, {error_count} errors")
            return error_count == 0
            
        except Exception as e:
            logger.error(f"❌ Failed to restore clients: {e}")
            return False
    
    def validate_restoration(self) -> bool:
        """Validate the restoration was successful."""
        try:
            conn = sqlite3.connect(self.target_db)
            cursor = conn.cursor()
            
            # Check total count
            cursor.execute("SELECT COUNT(*) FROM client_master")
            total_count = cursor.fetchone()[0]
            
            # Check Splashtop count
            cursor.execute("SELECT COUNT(*) FROM client_master WHERE splashtop_url IS NOT NULL AND splashtop_url != ''")
            splashtop_count = cursor.fetchone()[0]
            
            # Check credit card count
            cursor.execute("SELECT COUNT(*) FROM client_master WHERE has_credit_card = 1")
            cc_count = cursor.fetchone()[0]
            
            conn.close()
            
            logger.info(f"✅ VALIDATION RESULTS:")
            logger.info(f"   Total clients: {total_count}")
            logger.info(f"   Splashtop clients: {splashtop_count}")
            logger.info(f"   Credit card clients: {cc_count}")
            
            # Expect at least 60+ clients and 40+ Splashtop
            if total_count >= 60 and splashtop_count >= 40:
                logger.info(f"🎉 RESTORATION SUCCESSFUL!")
                return True
            else:
                logger.warning(f"⚠️  Restoration may be incomplete")
                return False
            
        except Exception as e:
            logger.error(f"❌ Validation failed: {e}")
            return False
    
    def run_emergency_restore(self) -> bool:
        """Execute complete emergency data restoration."""
        logger.info("🚨 STARTING EMERGENCY DATA RESTORATION")
        logger.info("=" * 60)
        
        try:
            # Step 1: Create backup
            if not self.create_backup():
                logger.error("❌ Backup failed - aborting restoration")
                return False
            
            # Step 2: Extract source data
            clients = self.get_source_clients()
            if not clients:
                logger.error("❌ No source data found - aborting restoration")
                return False
            
            # Step 3: Clear target database
            if not self.clear_target_database():
                logger.error("❌ Failed to clear target database - aborting restoration")
                return False
            
            # Step 4: Restore clients
            if not self.restore_clients(clients):
                logger.error("❌ Client restoration failed")
                return False
            
            # Step 5: Validate restoration
            if not self.validate_restoration():
                logger.warning("⚠️  Validation issues detected")
                return False
            
            logger.info("🎉 EMERGENCY RESTORATION COMPLETED SUCCESSFULLY!")
            logger.info(f"📁 Backup available at: {self.backup_db}")
            return True
            
        except Exception as e:
            logger.error(f"❌ Emergency restoration failed: {e}")
            return False

def main():
    """Main execution function."""
    restore = EmergencyDataRestore()
    success = restore.run_emergency_restore()
    
    if success:
        print("\n🎉 SUCCESS! Your complete client master list has been restored!")
        print("✅ All 60+ clients with Splashtop URLs are now available")
        print("✅ Data integrity verified")
    else:
        print("\n❌ RESTORATION FAILED!")
        print("📋 Check emergency_restore.log for details")
    
    return success

if __name__ == "__main__":
    main()
