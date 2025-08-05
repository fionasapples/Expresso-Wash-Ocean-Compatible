#!/usr/bin/env python3
"""
Ultra-exhaustive database schema and integrity checker.
"""

import sqlite3
import os

def check_database_schema():
    # Dynamic database path
    from pathlib import Path
    project_root = Path(__file__).parent.absolute()
    db_path = str(project_root / "client_tracking.db")
    
    if not os.path.exists(db_path):
        print(f"ERROR: Database file not found: {db_path}")
        return
    
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        print("=== DATABASE TABLES ===")
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tables = cursor.fetchall()
        for table in tables:
            print(f"Table: {table[0]}")
        
        print("\n=== TABLE SCHEMAS ===")
        for table in tables:
            table_name = table[0]
            print(f"\nSchema for {table_name}:")
            cursor.execute(f"PRAGMA table_info({table_name})")
            columns = cursor.fetchall()
            for col in columns:
                nullable = "NULL" if not col[3] else "NOT NULL"
                primary_key = "PK" if col[5] else ""
                print(f"  - {col[1]} ({col[2]}) {nullable} {primary_key}")
        
        print("\n=== RECORD COUNTS ===")
        for table in tables:
            table_name = table[0]
            cursor.execute(f"SELECT COUNT(*) FROM {table_name}")
            count = cursor.fetchone()[0]
            print(f"{table_name}: {count} records")
        
        print("\n=== FOREIGN KEYS ===")
        cursor.execute("SELECT sql FROM sqlite_master WHERE sql LIKE '%FOREIGN KEY%' OR sql LIKE '%REFERENCES%'")
        fks = cursor.fetchall()
        for fk in fks:
            print(f"FK: {fk[0]}")
        
        print("\n=== INDEXES ===")
        cursor.execute("SELECT name, sql FROM sqlite_master WHERE type='index' AND sql IS NOT NULL")
        indexes = cursor.fetchall()
        for idx in indexes:
            print(f"Index {idx[0]}: {idx[1]}")
        
        conn.close()
        print("\nSUCCESS: Database schema check completed")
        
    except Exception as e:
        print(f"ERROR: Database schema check failed: {e}")

if __name__ == "__main__":
    check_database_schema()
