#!/usr/bin/env python3
"""Verify clean database schema after credit card removal."""

import sqlite3

def verify_clean_database():
    try:
        conn = sqlite3.connect('client_tracking.db')
        cursor = conn.cursor()
        
        # Get all tables
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tables = [row[0] for row in cursor.fetchall()]
        print("Tables:", tables)
        
        # Check each table schema
        for table in tables:
            cursor.execute(f"PRAGMA table_info({table})")
            columns = [col[1] for col in cursor.fetchall()]
            print(f"{table}: {columns}")
        
        conn.close()
        
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    verify_clean_database()
