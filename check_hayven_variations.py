#!/usr/bin/env python3
"""
Check for case variations of Hayven and reconcile data
"""

import sqlite3

def check_hayven_variations():
    """Check for different case variations of Hayven in the database."""
    # Dynamic database path for root files
    from pathlib import Path
    project_root = Path(__file__).parent.absolute()
    db_path = str(project_root / "client_master.db")
    
    with sqlite3.connect(db_path) as db:
        # Find all employees with name variations of "hayven"
        cursor = db.execute("""
            SELECT id, name, is_clocked_in, pay_period_time_seconds, total_time_seconds
            FROM employees 
            WHERE LOWER(name) = 'hayven'
            ORDER BY id
        """)
        
        employees = cursor.fetchall()
        
        print("=== Employee Variations of 'Hayven' ===")
        for emp in employees:
            emp_id, name, is_clocked_in, pay_period_time, total_time = emp
            status = "CLOCKED IN" if is_clocked_in else "CLOCKED OUT"
            print(f"  ID: {emp_id}, Name: \"{name}\", Status: {status}")
            print(f"      Pay Period Time: {pay_period_time}s, Total Time: {total_time}s")
        
        # Check time entries for each employee
        print("\n=== Time Entries for Each Employee ===")
        for emp in employees:
            emp_id, name = emp[0], emp[1]
            cursor = db.execute("""
                SELECT COUNT(*), 
                       COUNT(CASE WHEN clock_out_time IS NULL THEN 1 END) as open_entries
                FROM time_entries 
                WHERE employee_id = ?
            """, (emp_id,))
            
            total_entries, open_entries = cursor.fetchone()
            print(f"  {name} (ID: {emp_id}): {total_entries} total entries, {open_entries} open")
        
        return employees

def reconcile_hayven_data():
    """Reconcile data between different case variations of Hayven."""
    employees = check_hayven_variations()
    
    if len(employees) <= 1:
        print(f"\n✅ Only {len(employees)} Hayven employee found. No reconciliation needed.")
        return
    
    print(f"\n🔄 Found {len(employees)} variations of Hayven. Reconciliation needed.")
    
    # Find the employee with the most time (assuming that's the correct one)
    primary_emp = max(employees, key=lambda x: x[3] or 0)  # Sort by pay_period_time_seconds
    primary_id, primary_name = primary_emp[0], primary_emp[1]
    
    print(f"📋 Primary employee: \"{primary_name}\" (ID: {primary_id}) with {primary_emp[3]}s pay period time")
    
    # List other employees to merge
    other_employees = [emp for emp in employees if emp[0] != primary_id]
    
    with sqlite3.connect("client_tracking.db") as db:
        for other_emp in other_employees:
            other_id, other_name = other_emp[0], other_emp[1]
            print(f"🔄 Merging \"{other_name}\" (ID: {other_id}) into \"{primary_name}\" (ID: {primary_id})")
            
            # Update time entries to point to primary employee
            cursor = db.execute("""
                UPDATE time_entries 
                SET employee_id = ? 
                WHERE employee_id = ?
            """, (primary_id, other_id))
            
            updated_entries = cursor.rowcount
            print(f"   ✅ Moved {updated_entries} time entries")
            
            # Delete the duplicate employee record
            cursor = db.execute("DELETE FROM employees WHERE id = ?", (other_id,))
            print(f"   ✅ Deleted duplicate employee record")
        
        db.commit()
        print(f"\n✅ Reconciliation complete! All Hayven data consolidated under \"{primary_name}\" (ID: {primary_id})")

if __name__ == "__main__":
    print("=== Hayven Case Variation Check ===")
    reconcile_hayven_data()
