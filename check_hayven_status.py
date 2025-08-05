#!/usr/bin/env python3
"""
Simple script to check Hayven's current time tracking status
"""

import sqlite3

def check_hayven_status():
    # Dynamic database path for root files
    from pathlib import Path
    project_root = Path(__file__).parent.absolute()
    db_path = str(project_root / "client_master.db")
    
    with sqlite3.connect(db_path) as db:
        # Get latest entries for Hayven (Employee ID 5)
        cursor = db.execute("""
            SELECT id, clock_in_time, clock_out_time, entry_source 
            FROM time_entries 
            WHERE employee_id = 5 
            ORDER BY id DESC 
            LIMIT 5
        """)
        
        entries = cursor.fetchall()
        
        print("Latest entries for Hayven (Employee ID 5):")
        for entry in entries:
            entry_id, clock_in, clock_out, source = entry
            status = "OPEN" if clock_out is None else "CLOSED"
            print(f"  ID: {entry_id}, Clock In: {clock_in}, Clock Out: {clock_out}, Status: {status}, Source: {source}")
        
        # Count open entries
        cursor = db.execute("SELECT COUNT(*) FROM time_entries WHERE employee_id = 5 AND clock_out_time IS NULL")
        open_count = cursor.fetchone()[0]
        print(f"\nOpen entries for Hayven: {open_count}")
        
        if open_count == 0:
            print("Status: Hayven can clock in")
        elif open_count == 1:
            print("Status: Hayven can clock out")
        else:
            print(f"Status: ERROR - {open_count} open entries (should be 0 or 1)")

if __name__ == "__main__":
    check_hayven_status()
