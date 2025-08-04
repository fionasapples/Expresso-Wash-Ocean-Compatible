#!/usr/bin/env python3
"""
Quick script to check database schema and understand client-website relationship
"""
import sqlite3

def check_database_schema():
    try:
        conn = sqlite3.connect('client_tracking.db')
        cursor = conn.cursor()
        
        print("=== DATABASE SCHEMA ===")
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tables = cursor.fetchall()
        
        for table in tables:
            table_name = table[0]
            print(f"\n--- TABLE: {table_name} ---")
            cursor.execute(f"PRAGMA table_info({table_name})")
            columns = cursor.fetchall()
            for col in columns:
                print(f"  {col[1]} {col[2]} {'NOT NULL' if col[3] else ''} {'PRIMARY KEY' if col[5] else ''}")
        
        print("\n=== SAMPLE DATA ===")
        
        # Check websites table
        print("\n--- WEBSITES ---")
        cursor.execute("SELECT * FROM websites LIMIT 5")
        websites = cursor.fetchall()
        for website in websites:
            print(f"  {website}")
        
        # Check client_master table
        print("\n--- CLIENT_MASTER ---")
        cursor.execute("SELECT * FROM client_master LIMIT 5")
        clients = cursor.fetchall()
        for client in clients:
            print(f"  {client}")
        
        # Check if there's a clients table
        print("\n--- CLIENTS (if exists) ---")
        try:
            cursor.execute("SELECT * FROM clients LIMIT 5")
            clients_table = cursor.fetchall()
            for client in clients_table:
                print(f"  {client}")
        except sqlite3.OperationalError as e:
            print(f"  No clients table: {e}")
        
        conn.close()
        
    except Exception as e:
        print(f"Error checking database: {e}")

if __name__ == "__main__":
    check_database_schema()
