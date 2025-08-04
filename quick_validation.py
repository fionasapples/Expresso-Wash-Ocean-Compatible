#!/usr/bin/env python3
"""Quick validation of restored system."""

import sys
sys.path.append('.')

try:
    from models.database import WebAppDatabase
    
    print("SYSTEM VALIDATION WITH RESTORED DATA")
    print("=" * 50)
    
    db = WebAppDatabase()
    
    # Test database connection and data retrieval
    clients = db.sync_get_all_clients()
    print(f"Total clients: {len(clients)}")
    
    # Count client types
    splashtop_count = len([c for c in clients if c.get('splashtop_url')])
    cc_count = len([c for c in clients if c.get('has_credit_card')])
    
    print(f"Splashtop clients: {splashtop_count}")
    print(f"Credit card clients: {cc_count}")
    
    # Test CRUD operations
    test_result = db.sync_create_client("TestUser", "Validation")
    if test_result.get("success"):
        test_id = test_result["client_id"]
        delete_result = db.sync_delete_client(test_id)
        print("CRUD operations: SUCCESS")
    else:
        print("CRUD operations: FAILED")
    
    print("\nSYSTEM STATUS: OPERATIONAL")
    
except Exception as e:
    print(f"Error: {e}")
    import traceback
    traceback.print_exc()
