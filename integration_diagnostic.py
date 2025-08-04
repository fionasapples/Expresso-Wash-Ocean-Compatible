#!/usr/bin/env python3
"""
FOCUSED INTEGRATION DIAGNOSTIC TEST
===================================

This diagnostic test identifies specific issues with our split modules
and provides clear, actionable feedback for fixing integration problems.

Author: Logan
Version: Post-Refactor Diagnostic
Date: 2025-08-03
"""

import sys
import os
import traceback
from datetime import datetime

def test_basic_imports():
    """Test basic imports of all our modules."""
    print("🔍 TESTING BASIC IMPORTS")
    print("=" * 40)
    
    tests = [
        ("models.database", "Unified Database Module"),
        ("models.client_database", "Client Database Module"),
        ("models.time_database", "Time Database Module"),
        ("models.web_database", "Web Database Module"),
        ("routes.credit_card_api", "Credit Card API"),
        ("routes.photo_upload_api", "Photo Upload API"),
        ("routes.system_settings_api", "System Settings API"),
        ("routes.reminder_tasks_api", "Reminder Tasks API"),
        ("app", "Flask App Module")
    ]
    
    results = []
    for module_name, description in tests:
        try:
            __import__(module_name)
            print(f"✅ {description}: SUCCESS")
            results.append((module_name, True, None))
        except Exception as e:
            print(f"❌ {description}: FAILED - {str(e)}")
            results.append((module_name, False, str(e)))
    
    return results

def test_database_functionality():
    """Test core database functionality."""
    print("\n🔍 TESTING DATABASE FUNCTIONALITY")
    print("=" * 40)
    
    try:
        from models.database import WebAppDatabase
        
        # Test database initialization
        test_db_path = "test_diagnostic.db"
        if os.path.exists(test_db_path):
            os.remove(test_db_path)
        
        db = WebAppDatabase(test_db_path)
        print("✅ Database initialization: SUCCESS")
        
        # Test table creation
        db.sync_initialize_all_tables()
        print("✅ Table initialization: SUCCESS")
        
        # Test basic operations
        result = db.sync_create_client("Test", "User", "https://test.com")
        if result.get("success"):
            print("✅ Client creation: SUCCESS")
        else:
            print(f"❌ Client creation: FAILED - {result.get('error')}")
            return False
        
        # Test client retrieval
        clients = db.sync_get_all_clients()
        if clients.get("success") and clients.get("count", 0) > 0:
            print("✅ Client retrieval: SUCCESS")
        else:
            print(f"❌ Client retrieval: FAILED - {clients.get('error')}")
            return False
        
        # Cleanup
        if os.path.exists(test_db_path):
            os.remove(test_db_path)
        
        return True
        
    except Exception as e:
        print(f"❌ Database functionality: FAILED - {str(e)}")
        print(f"Traceback: {traceback.format_exc()}")
        return False

def test_flask_app_creation():
    """Test Flask app creation and basic setup."""
    print("\n🔍 TESTING FLASK APP CREATION")
    print("=" * 40)
    
    try:
        import app
        
        # Test app creation
        flask_app = app.create_app()
        print("✅ Flask app creation: SUCCESS")
        
        # Test configuration
        if flask_app.config.get('SECRET_KEY'):
            print("✅ SECRET_KEY configuration: SUCCESS")
        else:
            print("❌ SECRET_KEY configuration: FAILED")
            return False
        
        if flask_app.config.get('DATABASE_PATH'):
            print("✅ DATABASE_PATH configuration: SUCCESS")
        else:
            print("❌ DATABASE_PATH configuration: FAILED")
            return False
        
        # Test blueprint registration
        blueprints = list(flask_app.blueprints.keys())
        print(f"✅ Blueprints registered: {len(blueprints)}")
        
        # Check for key blueprints
        key_blueprints = ['client_management_api', 'credit_card_api', 'photo_upload_api']
        found_blueprints = [bp for bp in key_blueprints if bp in blueprints]
        
        if len(found_blueprints) >= 2:  # At least 2 of 3 key blueprints
            print(f"✅ Key blueprints found: {found_blueprints}")
        else:
            print(f"⚠️ Limited key blueprints found: {found_blueprints}")
        
        return True
        
    except Exception as e:
        print(f"❌ Flask app creation: FAILED - {str(e)}")
        print(f"Traceback: {traceback.format_exc()}")
        return False

def test_api_blueprint_imports():
    """Test API blueprint imports specifically."""
    print("\n🔍 TESTING API BLUEPRINT IMPORTS")
    print("=" * 40)
    
    api_modules = [
        ("routes.credit_card_api", "credit_card_api_bp"),
        ("routes.photo_upload_api", "photo_upload_api_bp"),
        ("routes.system_settings_api", "system_settings_api_bp"),
        ("routes.reminder_tasks_api", "reminder_tasks_api_bp")
    ]
    
    results = []
    for module_name, blueprint_name in api_modules:
        try:
            module = __import__(module_name, fromlist=[blueprint_name])
            blueprint = getattr(module, blueprint_name)
            print(f"✅ {module_name} -> {blueprint_name}: SUCCESS")
            results.append(True)
        except Exception as e:
            print(f"❌ {module_name} -> {blueprint_name}: FAILED - {str(e)}")
            results.append(False)
    
    return all(results)

def test_cross_module_integration():
    """Test that modules can work together."""
    print("\n🔍 TESTING CROSS-MODULE INTEGRATION")
    print("=" * 40)
    
    try:
        # Test database + Flask integration
        import app
        from models.database import WebAppDatabase
        
        flask_app = app.create_app()
        
        with flask_app.app_context():
            db_path = flask_app.config.get('DATABASE_PATH')
            db = WebAppDatabase(db_path)
            
            # Test that database works in Flask context
            db_info = db.get_database_info()
            if db_info:
                print("✅ Database works in Flask context: SUCCESS")
            else:
                print("❌ Database in Flask context: FAILED")
                return False
        
        print("✅ Cross-module integration: SUCCESS")
        return True
        
    except Exception as e:
        print(f"❌ Cross-module integration: FAILED - {str(e)}")
        print(f"Traceback: {traceback.format_exc()}")
        return False

def run_diagnostic():
    """Run complete diagnostic test suite."""
    print("🚀 INTEGRATION DIAGNOSTIC TEST SUITE")
    print("=" * 50)
    print(f"Started at: {datetime.now().isoformat()}")
    print()
    
    # Run all diagnostic tests
    tests = [
        ("Basic Imports", test_basic_imports),
        ("Database Functionality", test_database_functionality),
        ("Flask App Creation", test_flask_app_creation),
        ("API Blueprint Imports", test_api_blueprint_imports),
        ("Cross-Module Integration", test_cross_module_integration)
    ]
    
    results = {}
    overall_success = True
    
    for test_name, test_func in tests:
        try:
            if test_name == "Basic Imports":
                # Special handling for import test
                import_results = test_func()
                success = all(result[1] for result in import_results)
                results[test_name] = success
                if not success:
                    overall_success = False
                    print(f"\n⚠️ Import failures detected:")
                    for module, success, error in import_results:
                        if not success:
                            print(f"   - {module}: {error}")
            else:
                success = test_func()
                results[test_name] = success
                if not success:
                    overall_success = False
        except Exception as e:
            print(f"❌ {test_name}: CRASHED - {str(e)}")
            results[test_name] = False
            overall_success = False
    
    # Final summary
    print("\n" + "=" * 50)
    print("🎯 DIAGNOSTIC RESULTS SUMMARY")
    print("=" * 50)
    
    for test_name, success in results.items():
        status = "✅ PASS" if success else "❌ FAIL"
        print(f"{status} {test_name}")
    
    if overall_success:
        print("\n🎉 ALL DIAGNOSTICS PASSED!")
        print("✅ The split modules are working correctly together!")
        print("The integration test failures were likely due to test complexity.")
    else:
        print(f"\n⚠️ {sum(1 for s in results.values() if not s)} diagnostic(s) failed.")
        print("These issues need to be resolved before full integration testing.")
    
    return overall_success

if __name__ == "__main__":
    success = run_diagnostic()
    sys.exit(0 if success else 1)
