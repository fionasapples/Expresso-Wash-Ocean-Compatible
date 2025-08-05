#!/usr/bin/env python3
"""
Fix Hayven's employee status to match the open time entry
"""

import sqlite3

def fix_hayven_status():
    """Update Hayven's employee record to reflect current clocked-in status."""
    # Dynamic database path for root files
    from pathlib import Path
    project_root = Path(__file__).parent.absolute()
    db_path = str(project_root / "client_master.db")
    
    with sqlite3.connect(db_path) as db:
        # Update Hayven's employee record to show clocked in
        cursor = db.execute("""
            UPDATE employees 
            SET is_clocked_in = 1, 
                current_clock_in_time = '2025-08-03T23:50:52.765452' 
            WHERE id = 5
        """)
        db.commit()
        
        print(f"Updated employee record: {cursor.rowcount} rows updated")
        
        # Verify the update
        cursor = db.execute("""
            SELECT name, is_clocked_in, current_clock_in_time 
            FROM employees 
            WHERE id = 5
        """)
        emp = cursor.fetchone()
        
        if emp:
            name, is_clocked_in, clock_in_time = emp
            status = "CLOCKED IN" if is_clocked_in else "CLOCKED OUT"
            print(f"Hayven status: Name={name}, Status={status}, Clock In Time={clock_in_time}")
        
        # Also verify the open time entry exists
        cursor = db.execute("""
            SELECT COUNT(*) 
            FROM time_entries 
            WHERE employee_id = 5 AND clock_out_time IS NULL
        """)
        open_count = cursor.fetchone()[0]
        print(f"Open time entries for Hayven: {open_count}")
        
        print("\n✅ Hayven's status has been synchronized!")
        print("The Time Toad bot should now work correctly for clock out.")

if __name__ == "__main__":
    fix_hayven_status()
