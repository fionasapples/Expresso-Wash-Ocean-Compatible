#!/usr/bin/env python3
"""Quick diagnostic to identify database issue."""

import sys
import os
sys.path.append('.')

# Set the correct database path
db_path = os.path.join(os.getcwd(), 'client_tracking.db')
print(f"Using database path: {db_path}")
print(f"Database exists: {os.path.exists(db_path)}")

try:
    from models.database import WebAppDatabase
    
    db = WebAppDatabase(db_path)
    
    # Test basic validation
    print("Testing validation...")
    validation = db.validate_client_data("Test", "User")
    print(f"Validation result: {validation}")
    
    # Test client creation with detailed error reporting
    print("\nTesting client creation...")
    result = db.sync_create_client(
        first_name="DiagnosticTest",
        last_name="User",
        splashtop_url="https://test.com",
        has_credit_card=False
    )
    print(f"Creation result: {result}")
    
    # If successful, clean up
    if result.get("success"):
        client_id = result["client_id"]
        delete_result = db.sync_delete_client(client_id)
        print(f"Cleanup result: {delete_result}")
    
except Exception as e:
    print(f"Error: {e}")
    import traceback
    traceback.print_exc()
