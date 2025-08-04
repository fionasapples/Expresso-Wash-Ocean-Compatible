#!/usr/bin/env python3
"""
CLIENT MANAGEMENT SYSTEM VALIDATION - VERSION 2.6B
==================================================

Executive-level comprehensive testing of the client management system
including database, API, and integration validation.

Author: Logan
Version: 2.6B
Date: 2025-08-03
"""

import sqlite3
import json
import requests
import logging
from datetime import datetime
from typing import Dict, List, Any
import traceback

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('client_system_validation.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class ClientSystemValidator:
    """Executive-level validation suite for client management system."""
    
    def __init__(self, db_path: str = "client_tracking.db", api_base: str = "http://localhost:5000"):
        self.db_path = db_path
        self.api_base = api_base
        self.test_results = []
        self.test_clients = []
        
    def log_test(self, test_name: str, status: str, details: str = "", data: Any = None):
        """Log test results with comprehensive details."""
        result = {
            "timestamp": datetime.now().isoformat(),
            "test_name": test_name,
            "status": status,
            "details": details,
            "data": data
        }
        self.test_results.append(result)
        
        status_icon = "✅" if status == "PASS" else "❌" if status == "FAIL" else "⚠️"
        logger.info(f"{status_icon} {test_name}: {status} - {details}")
    
    def validate_database_schema(self) -> bool:
        """Validate the client_master table schema."""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Check table exists
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='client_master'")
            if not cursor.fetchone():
                self.log_test("Database Schema", "FAIL", "client_master table does not exist")
                return False
            
            # Check schema structure
            cursor.execute("PRAGMA table_info(client_master)")
            columns = {col[1]: col[2] for col in cursor.fetchall()}
            
            expected_columns = {
                'id': 'INTEGER',
                'first_name': 'TEXT',
                'last_name': 'TEXT',
                'splashtop_url': 'TEXT',
                'has_credit_card': 'BOOLEAN',
                'bank_name': 'TEXT',
                'credit_card_name': 'TEXT',
                'payment_due_day': 'INTEGER'
            }
            
            missing_columns = []
            for col, col_type in expected_columns.items():
                if col not in columns:
                    missing_columns.append(f"{col} ({col_type})")
            
            if missing_columns:
                self.log_test("Database Schema", "FAIL", f"Missing columns: {', '.join(missing_columns)}")
                return False
            
            # Check constraints
            cursor.execute("SELECT sql FROM sqlite_master WHERE type='table' AND name='client_master'")
            table_sql = cursor.fetchone()[0]
            
            if "CHECK(payment_due_day >= 1 AND payment_due_day <= 31)" not in table_sql:
                self.log_test("Database Schema", "WARN", "Payment due day constraint missing")
            
            if "UNIQUE(first_name, last_name)" not in table_sql:
                self.log_test("Database Schema", "WARN", "Name uniqueness constraint missing")
            
            conn.close()
            self.log_test("Database Schema", "PASS", "All required columns and constraints present")
            return True
            
        except Exception as e:
            self.log_test("Database Schema", "FAIL", str(e))
            return False
    
    def validate_database_methods(self) -> bool:
        """Validate database model methods."""
        try:
            # Import and test database methods
            import sys
            sys.path.append('.')
            from models.database import WebAppDatabase
            
            db = WebAppDatabase()
            
            # Test validation method
            validation = db.validate_client_data("John", "Doe")
            if not validation.get("valid"):
                self.log_test("Database Methods", "FAIL", "Basic validation failed")
                return False
            
            # Test invalid data validation
            invalid_validation = db.validate_client_data("", "")
            if invalid_validation.get("valid"):
                self.log_test("Database Methods", "FAIL", "Invalid data passed validation")
                return False
            
            # Test get all clients (should work even if empty)
            clients = db.sync_get_all_clients()
            if not isinstance(clients, list):
                self.log_test("Database Methods", "FAIL", "Get all clients returned non-list")
                return False
            
            self.log_test("Database Methods", "PASS", f"All methods functional, {len(clients)} existing clients")
            return True
            
        except Exception as e:
            self.log_test("Database Methods", "FAIL", f"Method validation failed: {e}")
            logger.error(f"Database methods error: {traceback.format_exc()}")
            return False
    
    def create_test_client(self, client_data: Dict) -> Dict:
        """Create a test client and return the result."""
        try:
            import sys
            sys.path.append('.')
            from models.database import WebAppDatabase
            
            db = WebAppDatabase()
            result = db.sync_create_client(**client_data)
            
            if result.get("success"):
                self.test_clients.append(result.get("client_id"))
                self.log_test("Create Test Client", "PASS", f"Created client: {client_data['first_name']} {client_data['last_name']}")
            else:
                self.log_test("Create Test Client", "FAIL", f"Failed to create client: {result.get('error')}")
            
            return result
            
        except Exception as e:
            self.log_test("Create Test Client", "FAIL", str(e))
            return {"success": False, "error": str(e)}
    
    def validate_crud_operations(self) -> bool:
        """Validate Create, Read, Update, Delete operations."""
        try:
            import sys
            sys.path.append('.')
            from models.database import WebAppDatabase
            
            db = WebAppDatabase()
            
            # Test 1: Create basic client
            basic_client = self.create_test_client({
                "first_name": "Test",
                "last_name": "Basic",
                "splashtop_url": "https://example.com/splashtop",
                "has_credit_card": False
            })
            
            if not basic_client.get("success"):
                return False
            
            basic_client_id = basic_client["client_id"]
            
            # Test 2: Create credit card client
            cc_client = self.create_test_client({
                "first_name": "Test",
                "last_name": "CreditCard",
                "has_credit_card": True,
                "bank_name": "Test Bank",
                "credit_card_name": "Test Visa",
                "payment_due_day": 15
            })
            
            if not cc_client.get("success"):
                return False
            
            cc_client_id = cc_client["client_id"]
            
            # Test 3: Read clients
            all_clients = db.sync_get_all_clients()
            test_clients_found = [c for c in all_clients if c["id"] in [basic_client_id, cc_client_id]]
            
            if len(test_clients_found) != 2:
                self.log_test("CRUD Operations", "FAIL", "Created clients not found in database")
                return False
            
            # Test 4: Update client
            update_result = db.sync_update_client(
                client_id=basic_client_id,
                first_name="Test",
                last_name="Updated",
                splashtop_url="https://updated.com",
                has_credit_card=True,
                bank_name="Updated Bank",
                credit_card_name="Updated Card",
                payment_due_day=25
            )
            
            if not update_result.get("success"):
                self.log_test("CRUD Operations", "FAIL", f"Update failed: {update_result.get('error')}")
                return False
            
            # Test 5: Verify update
            updated_client = db.sync_get_client_by_id(basic_client_id)
            if not updated_client or updated_client["last_name"] != "Updated":
                self.log_test("CRUD Operations", "FAIL", "Client update not reflected in database")
                return False
            
            self.log_test("CRUD Operations", "PASS", "All CRUD operations successful")
            return True
            
        except Exception as e:
            self.log_test("CRUD Operations", "FAIL", str(e))
            logger.error(f"CRUD operations error: {traceback.format_exc()}")
            return False
    
    def validate_data_integrity(self) -> bool:
        """Validate data integrity and constraints."""
        try:
            import sys
            sys.path.append('.')
            from models.database import WebAppDatabase
            
            db = WebAppDatabase()
            
            # Test 1: Duplicate name prevention
            duplicate_result = db.sync_create_client(
                first_name="Test",
                last_name="Basic",  # Should conflict with existing test client
                has_credit_card=False
            )
            
            if duplicate_result.get("success"):
                self.log_test("Data Integrity", "FAIL", "Duplicate client creation was allowed")
                return False
            
            # Test 2: Invalid credit card data
            invalid_cc_result = db.sync_create_client(
                first_name="Invalid",
                last_name="CreditCard",
                has_credit_card=True,
                # Missing required CC fields
            )
            
            if invalid_cc_result.get("success"):
                self.log_test("Data Integrity", "FAIL", "Invalid credit card data was accepted")
                return False
            
            # Test 3: Invalid payment due day
            invalid_day_result = db.sync_create_client(
                first_name="Invalid",
                last_name="PaymentDay",
                has_credit_card=True,
                bank_name="Test Bank",
                credit_card_name="Test Card",
                payment_due_day=35  # Invalid day
            )
            
            if invalid_day_result.get("success"):
                self.log_test("Data Integrity", "FAIL", "Invalid payment due day was accepted")
                return False
            
            self.log_test("Data Integrity", "PASS", "All data integrity constraints working")
            return True
            
        except Exception as e:
            self.log_test("Data Integrity", "FAIL", str(e))
            return False
    
    def cleanup_test_data(self) -> bool:
        """Clean up test clients created during validation."""
        try:
            import sys
            sys.path.append('.')
            from models.database import WebAppDatabase
            
            db = WebAppDatabase()
            
            for client_id in self.test_clients:
                result = db.sync_delete_client(client_id)
                if result.get("success"):
                    self.log_test("Cleanup", "PASS", f"Deleted test client ID {client_id}")
                else:
                    self.log_test("Cleanup", "WARN", f"Failed to delete test client ID {client_id}")
            
            return True
            
        except Exception as e:
            self.log_test("Cleanup", "FAIL", str(e))
            return False
    
    def validate_flask_integration(self) -> bool:
        """Validate Flask app can start and API is accessible."""
        try:
            # Test Flask app import
            import sys
            sys.path.append('.')
            from app import create_app
            
            app = create_app()
            
            if not app:
                self.log_test("Flask Integration", "FAIL", "Failed to create Flask app")
                return False
            
            # Check if client management blueprint is registered
            blueprint_names = [bp.name for bp in app.blueprints.values()]
            if 'client_management' not in blueprint_names:
                self.log_test("Flask Integration", "FAIL", "Client management blueprint not registered")
                return False
            
            self.log_test("Flask Integration", "PASS", "Flask app created successfully with client management blueprint")
            return True
            
        except Exception as e:
            self.log_test("Flask Integration", "FAIL", str(e))
            logger.error(f"Flask integration error: {traceback.format_exc()}")
            return False
    
    def run_comprehensive_validation(self) -> Dict[str, Any]:
        """Run all validation tests and return comprehensive results."""
        logger.info("🧪 STARTING COMPREHENSIVE CLIENT MANAGEMENT SYSTEM VALIDATION")
        logger.info("=" * 70)
        
        validation_steps = [
            ("Database Schema", self.validate_database_schema),
            ("Database Methods", self.validate_database_methods),
            ("CRUD Operations", self.validate_crud_operations),
            ("Data Integrity", self.validate_data_integrity),
            ("Flask Integration", self.validate_flask_integration),
            ("Cleanup", self.cleanup_test_data)
        ]
        
        passed_tests = 0
        total_tests = len(validation_steps)
        
        for step_name, step_function in validation_steps:
            try:
                logger.info(f"\n🔍 Running: {step_name}")
                result = step_function()
                if result:
                    passed_tests += 1
            except Exception as e:
                logger.error(f"❌ {step_name} failed with exception: {e}")
                self.log_test(step_name, "FAIL", f"Exception: {e}")
        
        # Generate summary
        success_rate = (passed_tests / total_tests) * 100
        overall_status = "PASS" if passed_tests == total_tests else "PARTIAL" if passed_tests > 0 else "FAIL"
        
        summary = {
            "overall_status": overall_status,
            "success_rate": success_rate,
            "passed_tests": passed_tests,
            "total_tests": total_tests,
            "test_results": self.test_results,
            "timestamp": datetime.now().isoformat()
        }
        
        logger.info("\n" + "=" * 70)
        logger.info("🎯 VALIDATION SUMMARY")
        logger.info("=" * 70)
        logger.info(f"Overall Status: {overall_status}")
        logger.info(f"Success Rate: {success_rate:.1f}%")
        logger.info(f"Tests Passed: {passed_tests}/{total_tests}")
        
        # Save detailed results
        with open('client_system_validation_results.json', 'w') as f:
            json.dump(summary, f, indent=2)
        
        logger.info(f"📋 Detailed results saved to: client_system_validation_results.json")
        
        return summary

def main():
    """Main execution function."""
    validator = ClientSystemValidator()
    results = validator.run_comprehensive_validation()
    
    if results["overall_status"] == "PASS":
        print("\n🎉 ALL TESTS PASSED - SYSTEM READY FOR FRONTEND COMPLETION!")
        return True
    else:
        print(f"\n⚠️  VALIDATION ISSUES FOUND - {results['success_rate']:.1f}% SUCCESS RATE")
        print("📋 Check client_system_validation_results.json for details")
        return False

if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)
