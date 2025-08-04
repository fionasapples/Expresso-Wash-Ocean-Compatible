#!/usr/bin/env python3
"""
Find clients assigned to test user for Splashtop testing
"""

import sqlite3

def find_assigned_clients():
    """Find clients assigned to whenthepawn24 with Splashtop URLs"""
    print("FINDING ASSIGNED CLIENTS WITH SPLASHTOP")
    print("=" * 40)
    
    try:
        with sqlite3.connect('client_tracking.db') as db:
            db.row_factory = sqlite3.Row
            
            # Find clients assigned to whenthepawn24 with Splashtop mapping
            cursor = db.execute("""
                SELECT 
                    c.id,
                    c.name,
                    c.assigned_to,
                    c.splashtop_computer_id,
                    cm.splashtop_url
                FROM clients c
                LEFT JOIN client_master cm ON c.splashtop_computer_id = cm.id
                WHERE c.assigned_to = 'whenthepawn24'
                AND c.splashtop_computer_id IS NOT NULL 
                AND c.splashtop_computer_id != 'None'
            """)
            
            rows = cursor.fetchall()
            if rows:
                print("Clients assigned to 'whenthepawn24' with Splashtop:")
                for row in rows:
                    print(f"  Client {row['id']} ({row['name']}):")
                    print(f"    splashtop_computer_id: '{row['splashtop_computer_id']}'")
                    print(f"    splashtop_url: '{row['splashtop_url']}'")
                    print()
                
                # Return the first valid client ID for testing
                return rows[0]['id']
            else:
                print("❌ No clients assigned to 'whenthepawn24' with Splashtop URLs")
                
                # Check what clients are assigned to this user (without Splashtop requirement)
                cursor = db.execute("""
                    SELECT id, name, assigned_to, splashtop_computer_id
                    FROM clients 
                    WHERE assigned_to = 'whenthepawn24'
                """)
                
                all_assigned = cursor.fetchall()
                if all_assigned:
                    print("\nAll clients assigned to 'whenthepawn24':")
                    for row in all_assigned:
                        print(f"  Client {row['id']} ({row['name']}): splashtop_computer_id = '{row['splashtop_computer_id']}'")
                else:
                    print("\n❌ NO clients assigned to 'whenthepawn24' at all")
                
                return None
                
    except Exception as e:
        print(f"Error: {e}")
        return None

if __name__ == "__main__":
    client_id = find_assigned_clients()
    if client_id:
        print(f"\n✅ Use Client ID {client_id} for Splashtop testing")
    else:
        print("\n❌ No suitable client found for testing")
