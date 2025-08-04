#!/usr/bin/env python3
"""
Check Splashtop URLs in client_master for specific IDs
"""

import sqlite3

def check_splashtop_urls():
    """Check Splashtop URLs for specific client_master IDs"""
    print("CHECKING SPLASHTOP URLs IN CLIENT_MASTER")
    print("=" * 40)
    
    try:
        with sqlite3.connect('client_tracking.db') as db:
            db.row_factory = sqlite3.Row
            
            # Check specific IDs that clients are mapped to
            target_ids = [26, 30]  # Adam Soriano (ID 9) -> 26, Alyssa Ambrosini (ID 6) -> 30
            
            for target_id in target_ids:
                cursor = db.execute("""
                    SELECT id, first_name, last_name, splashtop_url
                    FROM client_master 
                    WHERE id = ?
                """, (target_id,))
                
                row = cursor.fetchone()
                if row:
                    print(f"client_master ID {row['id']} ({row['first_name']} {row['last_name']}):")
                    print(f"  splashtop_url: '{row['splashtop_url']}'")
                    
                    if row['splashtop_url'] and row['splashtop_url'] != 'None':
                        print(f"  ✅ Has valid Splashtop URL")
                    else:
                        print(f"  ❌ No valid Splashtop URL (None or empty)")
                else:
                    print(f"❌ client_master ID {target_id} not found")
                print()
            
            # Also check if there are any client_master records with actual URLs
            print("Checking for any client_master records with actual Splashtop URLs...")
            cursor = db.execute("""
                SELECT id, first_name, last_name, splashtop_url
                FROM client_master 
                WHERE splashtop_url IS NOT NULL 
                AND splashtop_url != 'None' 
                AND splashtop_url != ''
                LIMIT 5
            """)
            
            rows = cursor.fetchall()
            if rows:
                print("Found client_master records with Splashtop URLs:")
                for row in rows:
                    print(f"  ID {row['id']} ({row['first_name']} {row['last_name']}): {row['splashtop_url']}")
            else:
                print("❌ NO client_master records found with valid Splashtop URLs!")
                print("   This suggests the Splashtop URLs were not properly migrated to client_master")
                
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    check_splashtop_urls()
