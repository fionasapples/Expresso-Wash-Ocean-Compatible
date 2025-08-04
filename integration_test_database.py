#!/usr/bin/env python3
"""
COMPREHENSIVE DATABASE INTEGRATION TEST SUITE
==============================================

This test suite thoroughly validates that all split database modules
work together perfectly in the ecosystem after our major refactoring.

Tests cover:
- Database module imports and initialization
- Cross-module functionality and integration
- Unified database interface
- All specialized module operations
- Error handling and edge cases
- Performance and reliability

Author: Logan
Version: Post-Refactor Integration Test
Date: 2025-08-03
"""

import sys
import os
import sqlite3
import asyncio
import logging
from datetime import datetime, timedelta
import traceback

# Setup logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class DatabaseIntegrationTester:
    """Comprehensive integration tester for all database modules."""
    
    def __init__(self):
        self.test_results = []
        self.test_db_path = "test_integration_database.db"
        self.cleanup_files = []
        
    def log_test(self, category, status, message, details=None):
        """Log test results with comprehensive details."""
        result = {
            'timestamp': datetime.now().isoformat(),
            'category': category,
            'status': status,
            'message': message,
            'details': details or ""
        }
        self.test_results.append(result)
        
        status_emoji = "✅" if status == "PASS" else "❌" if status == "FAIL" else "⚠️"
        print(f"{status_emoji} [{category}] {message}")
        if details:
            print(f"    Details: {details}")
    
    def test_database_imports(self):
        """Test 1: Verify all database module imports work correctly."""
        print("\n🔍 TEST 1: DATABASE MODULE IMPORTS")
        print("=" * 50)
        
        try:
            # Test unified database import
            from models.database import WebAppDatabase
            self.log_test("Imports", "PASS", "Unified WebAppDatabase import successful")
            
            # Test individual module imports
            from models.client_database_unified import ClientDatabase
            self.log_test("Imports", "PASS", "ClientDatabase import successful")
            
            from models.time_database import TimeDatabase
            self.log_test("Imports", "PASS", "TimeDatabase import successful")
            
            from models.web_database import WebDatabase
            self.log_test("Imports", "PASS", "WebDatabase import successful")
            
            # Test database initialization
            db = WebAppDatabase(self.test_db_path)
            self.log_test("Imports", "PASS", "WebAppDatabase initialization successful")
            
            # Verify inheritance chain
            if isinstance(db, ClientDatabase) and isinstance(db, TimeDatabase) and isinstance(db, WebDatabase):
                self.log_test("Imports", "PASS", "Multiple inheritance working correctly")
            else:
                self.log_test("Imports", "FAIL", "Multiple inheritance not working properly")
                return False
            
            return True
            
        except Exception as e:
            self.log_test("Imports", "FAIL", f"Import error: {str(e)}", traceback.format_exc())
            return False
    
    def test_database_initialization(self):
        """Test 2: Verify database initialization and table setup."""
        print("\n🔍 TEST 2: DATABASE INITIALIZATION")
        print("=" * 50)
        
        try:
            from models.database import WebAppDatabase
            
            # Clean slate for testing
            if os.path.exists(self.test_db_path):
                os.remove(self.test_db_path)
            
            db = WebAppDatabase(self.test_db_path)
            
            # Test synchronous table initialization
            db.sync_initialize_all_tables()
            self.log_test("Initialization", "PASS", "Synchronous table initialization successful")
            
            # Verify database file was created
            if os.path.exists(self.test_db_path):
                self.log_test("Initialization", "PASS", "Database file created successfully")
            else:
                self.log_test("Initialization", "FAIL", "Database file not created")
                return False
            
            # Test database connection
            conn = sqlite3.connect(self.test_db_path)
            cursor = conn.cursor()
            
            # Verify key tables exist
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
            tables = [row[0] for row in cursor.fetchall()]
            
            required_tables = ['client_master', 'web_users', 'employees', 'time_entries', 'websites']
            for table in required_tables:
                if table in tables:
                    self.log_test("Initialization", "PASS", f"Table '{table}' created successfully")
                else:
                    self.log_test("Initialization", "FAIL", f"Table '{table}' missing")
            
            conn.close()
            return True
            
        except Exception as e:
            self.log_test("Initialization", "FAIL", f"Initialization error: {str(e)}", traceback.format_exc())
            return False
    
    def test_client_database_operations(self):
        """Test 3: Verify client database operations work correctly."""
        print("\n🔍 TEST 3: CLIENT DATABASE OPERATIONS")
        print("=" * 50)
        
        try:
            from models.database import WebAppDatabase
            db = WebAppDatabase(self.test_db_path)
            
            # Test client creation
            result = db.sync_create_client(
                first_name="Test",
                last_name="Client",
                splashtop_url="https://test.example.com",
                has_credit_card=True,
                bank_name="Test Bank",
                credit_card_name="Test Card",
                payment_due_day=15
            )
            
            if result.get("success"):
                client_id = result.get("client_id")
                self.log_test("Client DB", "PASS", f"Client creation successful (ID: {client_id})")
            else:
                self.log_test("Client DB", "FAIL", f"Client creation failed: {result.get('error')}")
                return False
            
            # Test client retrieval
            all_clients = db.sync_get_all_clients()
            if all_clients.get("success") and len(all_clients.get("data", [])) > 0:
                self.log_test("Client DB", "PASS", f"Client retrieval successful ({all_clients.get('count')} clients)")
            else:
                self.log_test("Client DB", "FAIL", "Client retrieval failed")
                return False
            
            # Test client update
            update_result = db.sync_update_client(
                client_id=client_id,
                first_name="Updated",
                last_name="Client",
                splashtop_url="https://updated.example.com"
            )
            
            if update_result.get("success"):
                self.log_test("Client DB", "PASS", "Client update successful")
            else:
                self.log_test("Client DB", "FAIL", f"Client update failed: {update_result.get('error')}")
                return False
            
            # Test validation
            validation = db.validate_client_data("Valid", "Name")
            if validation.get("valid"):
                self.log_test("Client DB", "PASS", "Client validation working correctly")
            else:
                self.log_test("Client DB", "FAIL", "Client validation failed")
                return False
            
            return True
            
        except Exception as e:
            self.log_test("Client DB", "FAIL", f"Client operations error: {str(e)}", traceback.format_exc())
            return False
    
    def test_time_database_operations(self):
        """Test 4: Verify time tracking database operations work correctly."""
        print("\n🔍 TEST 4: TIME DATABASE OPERATIONS")
        print("=" * 50)
        
        try:
            from models.database import WebAppDatabase
            db = WebAppDatabase(self.test_db_path)
            
            # Test employee operations (sync wrappers)
            clock_in_time = datetime.now().isoformat()
            
            # Test clock in
            clock_in_result = db.sync_clock_in_employee("Test Employee", clock_in_time, "test")
            if clock_in_result:
                self.log_test("Time DB", "PASS", "Employee clock in successful")
            else:
                self.log_test("Time DB", "FAIL", "Employee clock in failed")
                return False
            
            # Test employee status
            status = db.sync_get_employee_status("Test Employee")
            if status and status.get('is_clocked_in'):
                self.log_test("Time DB", "PASS", "Employee status retrieval successful")
            else:
                self.log_test("Time DB", "FAIL", "Employee status retrieval failed")
                return False
            
            # Test clock out
            clock_out_time = (datetime.now() + timedelta(hours=1)).isoformat()
            clock_out_result = db.sync_clock_out_employee("Test Employee", clock_out_time)
            if clock_out_result and clock_out_result.get('shift_seconds', 0) > 0:
                self.log_test("Time DB", "PASS", f"Employee clock out successful ({clock_out_result.get('shift_seconds')} seconds)")
            else:
                self.log_test("Time DB", "FAIL", "Employee clock out failed")
                return False
            
            # Test all employees retrieval
            all_employees = db.sync_get_all_employees()
            if all_employees and len(all_employees) > 0:
                self.log_test("Time DB", "PASS", f"All employees retrieval successful ({len(all_employees)} employees)")
            else:
                self.log_test("Time DB", "FAIL", "All employees retrieval failed")
                return False
            
            return True
            
        except Exception as e:
            self.log_test("Time DB", "FAIL", f"Time operations error: {str(e)}", traceback.format_exc())
            return False
    
    def test_web_database_operations(self):
        """Test 5: Verify web database operations work correctly."""
        print("\n🔍 TEST 5: WEB DATABASE OPERATIONS")
        print("=" * 50)
        
        try:
            from models.database import WebAppDatabase
            db = WebAppDatabase(self.test_db_path)
            
            # Test website creation
            website_id = db.sync_create_website("Test Website", "https://test.com", "Test description")
            if website_id:
                self.log_test("Web DB", "PASS", f"Website creation successful (ID: {website_id})")
            else:
                self.log_test("Web DB", "FAIL", "Website creation failed")
                return False
            
            # Test website retrieval
            websites = db.sync_get_all_websites()
            if websites and len(websites) > 0:
                self.log_test("Web DB", "PASS", f"Website retrieval successful ({len(websites)} websites)")
            else:
                self.log_test("Web DB", "FAIL", "Website retrieval failed")
                return False
            
            # Test user creation
            user_id = db.sync_create_or_update_user("testuser", "Test User")
            if user_id:
                self.log_test("Web DB", "PASS", f"User creation successful (ID: {user_id})")
            else:
                self.log_test("Web DB", "FAIL", "User creation failed")
                return False
            
            # Test user session management
            session_result = db.sync_update_user_session("testuser", "test_session_token")
            if session_result:
                self.log_test("Web DB", "PASS", "User session update successful")
            else:
                self.log_test("Web DB", "FAIL", "User session update failed")
                return False
            
            # Test session validation
            validation_result = db.sync_validate_user_session("testuser", "test_session_token")
            if validation_result:
                self.log_test("Web DB", "PASS", "User session validation successful")
            else:
                self.log_test("Web DB", "FAIL", "User session validation failed")
                return False
            
            return True
            
        except Exception as e:
            self.log_test("Web DB", "FAIL", f"Web operations error: {str(e)}", traceback.format_exc())
            return False
    
    def test_cross_module_integration(self):
        """Test 6: Verify cross-module functionality works correctly."""
        print("\n🔍 TEST 6: CROSS-MODULE INTEGRATION")
        print("=" * 50)
        
        try:
            from models.database import WebAppDatabase
            db = WebAppDatabase(self.test_db_path)
            
            # Test that all modules can access the same database
            # Create a client, then verify time tracking can reference it
            
            # Create client
            client_result = db.sync_create_client("Integration", "Test")
            if not client_result.get("success"):
                self.log_test("Integration", "FAIL", "Failed to create client for integration test")
                return False
            
            # Create employee with same name pattern
            clock_in_result = db.sync_clock_in_employee("Integration Test", datetime.now().isoformat())
            if not clock_in_result:
                self.log_test("Integration", "FAIL", "Failed to create employee for integration test")
                return False
            
            # Verify both exist in same database
            clients = db.sync_get_all_clients()
            employees = db.sync_get_all_employees()
            
            if (clients.get("success") and clients.get("count", 0) > 0 and 
                employees and len(employees) > 0):
                self.log_test("Integration", "PASS", "Cross-module data integration successful")
            else:
                self.log_test("Integration", "FAIL", "Cross-module data integration failed")
                return False
            
            # Test database info method
            db_info = db.get_database_info()
            if db_info and "modules" in db_info:
                self.log_test("Integration", "PASS", f"Database info retrieval successful ({len(db_info['modules'])} modules)")
            else:
                self.log_test("Integration", "FAIL", "Database info retrieval failed")
                return False
            
            return True
            
        except Exception as e:
            self.log_test("Integration", "FAIL", f"Integration error: {str(e)}", traceback.format_exc())
            return False
    
    def test_error_handling(self):
        """Test 7: Verify error handling works correctly across all modules."""
        print("\n🔍 TEST 7: ERROR HANDLING")
        print("=" * 50)
        
        try:
            from models.database import WebAppDatabase
            db = WebAppDatabase(self.test_db_path)
            
            # Test invalid client creation
            invalid_result = db.sync_create_client("", "")  # Empty names
            if not invalid_result.get("success") and "error" in invalid_result:
                self.log_test("Error Handling", "PASS", "Invalid client creation properly rejected")
            else:
                self.log_test("Error Handling", "FAIL", "Invalid client creation not properly handled")
                return False
            
            # Test duplicate client creation
            db.sync_create_client("Duplicate", "Test")
            duplicate_result = db.sync_create_client("Duplicate", "Test")
            if not duplicate_result.get("success") and "duplicate" in duplicate_result.get("error", "").lower():
                self.log_test("Error Handling", "PASS", "Duplicate client creation properly rejected")
            else:
                self.log_test("Error Handling", "FAIL", "Duplicate client creation not properly handled")
                return False
            
            # Test invalid client update
            invalid_update = db.sync_update_client(99999, "NonExistent", "Client")
            if not invalid_update.get("success") and "not found" in invalid_update.get("error", "").lower():
                self.log_test("Error Handling", "PASS", "Invalid client update properly rejected")
            else:
                self.log_test("Error Handling", "FAIL", "Invalid client update not properly handled")
                return False
            
            # Test clock out without clock in
            invalid_clock_out = db.sync_clock_out_employee("NonExistent Employee", datetime.now().isoformat())
            if not invalid_clock_out:
                self.log_test("Error Handling", "PASS", "Invalid clock out properly rejected")
            else:
                self.log_test("Error Handling", "FAIL", "Invalid clock out not properly handled")
                return False
            
            return True
            
        except Exception as e:
            self.log_test("Error Handling", "FAIL", f"Error handling test error: {str(e)}", traceback.format_exc())
            return False
    
    def test_performance_and_reliability(self):
        """Test 8: Verify performance and reliability of the integrated system."""
        print("\n🔍 TEST 8: PERFORMANCE AND RELIABILITY")
        print("=" * 50)
        
        try:
            from models.database import WebAppDatabase
            import time
            
            # Test multiple database instances
            db1 = WebAppDatabase(self.test_db_path)
            db2 = WebAppDatabase(self.test_db_path)
            
            # Test concurrent operations
            start_time = time.time()
            
            # Batch operations test
            for i in range(10):
                result = db1.sync_create_client(f"Perf{i}", f"Test{i}")
                if not result.get("success"):
                    self.log_test("Performance", "FAIL", f"Batch client creation failed at iteration {i}")
                    return False
            
            batch_time = time.time() - start_time
            self.log_test("Performance", "PASS", f"Batch operations completed in {batch_time:.2f} seconds")
            
            # Test data consistency across instances
            clients1 = db1.sync_get_all_clients()
            clients2 = db2.sync_get_all_clients()
            
            if (clients1.get("count") == clients2.get("count") and 
                clients1.get("count", 0) >= 10):
                self.log_test("Performance", "PASS", "Data consistency across instances verified")
            else:
                self.log_test("Performance", "FAIL", "Data consistency issues detected")
                return False
            
            # Test memory usage (basic check)
            import psutil
            process = psutil.Process()
            memory_mb = process.memory_info().rss / 1024 / 1024
            
            if memory_mb < 100:  # Reasonable memory usage
                self.log_test("Performance", "PASS", f"Memory usage acceptable ({memory_mb:.1f} MB)")
            else:
                self.log_test("Performance", "WARN", f"High memory usage detected ({memory_mb:.1f} MB)")
            
            return True
            
        except Exception as e:
            self.log_test("Performance", "FAIL", f"Performance test error: {str(e)}", traceback.format_exc())
            return False
    
    def cleanup(self):
        """Clean up test files and resources."""
        try:
            if os.path.exists(self.test_db_path):
                os.remove(self.test_db_path)
            for file_path in self.cleanup_files:
                if os.path.exists(file_path):
                    os.remove(file_path)
            print("\n🧹 Cleanup completed successfully")
        except Exception as e:
            print(f"\n⚠️ Cleanup warning: {e}")
    
    def run_all_tests(self):
        """Run the complete integration test suite."""
        print("🚀 COMPREHENSIVE DATABASE INTEGRATION TEST SUITE")
        print("=" * 60)
        print(f"Started at: {datetime.now().isoformat()}")
        print()
        
        tests = [
            self.test_database_imports,
            self.test_database_initialization,
            self.test_client_database_operations,
            self.test_time_database_operations,
            self.test_web_database_operations,
            self.test_cross_module_integration,
            self.test_error_handling,
            self.test_performance_and_reliability
        ]
        
        passed = 0
        failed = 0
        
        for test in tests:
            try:
                if test():
                    passed += 1
                else:
                    failed += 1
            except Exception as e:
                failed += 1
                self.log_test("Test Runner", "FAIL", f"Test {test.__name__} crashed: {str(e)}")
        
        # Generate comprehensive report
        print("\n" + "=" * 60)
        print("🎯 FINAL TEST RESULTS")
        print("=" * 60)
        
        total_tests = passed + failed
        success_rate = (passed / total_tests * 100) if total_tests > 0 else 0
        
        print(f"Total Tests: {total_tests}")
        print(f"Passed: {passed} ✅")
        print(f"Failed: {failed} ❌")
        print(f"Success Rate: {success_rate:.1f}%")
        
        if failed == 0:
            print("\n🎉 ALL TESTS PASSED! Integration is PERFECT!")
            print("✅ The split database modules work together flawlessly!")
        else:
            print(f"\n⚠️ {failed} test(s) failed. Review the details above.")
        
        # Detailed results
        print("\n📊 DETAILED RESULTS:")
        for result in self.test_results:
            status_emoji = "✅" if result['status'] == "PASS" else "❌" if result['status'] == "FAIL" else "⚠️"
            print(f"{status_emoji} [{result['category']}] {result['message']}")
        
        self.cleanup()
        return failed == 0

if __name__ == "__main__":
    tester = DatabaseIntegrationTester()
    success = tester.run_all_tests()
    sys.exit(0 if success else 1)
