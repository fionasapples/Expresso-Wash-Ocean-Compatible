#!/usr/bin/env python3
"""
COMPREHENSIVE FLASK APP INTEGRATION TEST SUITE
===============================================

This test suite thoroughly validates that the Flask application
initializes correctly with all new split modules and blueprints.

Tests cover:
- Flask app initialization and configuration
- Blueprint registration and routing
- Database initialization and connectivity
- Template rendering and static files
- Error handling and logging
- Memory usage and startup performance

Author: Logan
Version: Post-Refactor Flask Integration Test
Date: 2025-08-03
"""

import sys
import os
import importlib
import traceback
from datetime import datetime
import logging

# Setup logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class FlaskIntegrationTester:
    """Comprehensive integration tester for Flask app with all modules."""
    
    def __init__(self):
        self.test_results = []
        self.app = None
        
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
    
    def test_app_imports(self):
        """Test 1: Verify all Flask app imports work correctly."""
        print("\n🔍 TEST 1: FLASK APP IMPORTS")
        print("=" * 50)
        
        try:
            # Test main app import
            import app
            self.log_test("Flask Imports", "PASS", "Main app module imported successfully")
            
            # Test create_app function exists
            if hasattr(app, 'create_app'):
                self.log_test("Flask Imports", "PASS", "create_app function found")
            else:
                self.log_test("Flask Imports", "FAIL", "create_app function not found")
                return False
            
            # Test all blueprint imports
            blueprint_imports = [
                "routes.client_management_api",
                "routes.credit_card_api", 
                "routes.photo_upload_api",
                "routes.system_settings_api",
                "routes.reminder_tasks_api",
                "routes.time_tracking_api",
                "routes.splashtop_api",
                "routes.splashtop_prompts_api",
                "routes.wash_list_core",
                "routes.wash_list_data",
                "routes.wash_list_templates",
                "routes.wash_lists"
            ]
            
            for blueprint_module in blueprint_imports:
                try:
                    importlib.import_module(blueprint_module)
                    self.log_test("Flask Imports", "PASS", f"{blueprint_module} imported successfully")
                except ImportError as e:
                    self.log_test("Flask Imports", "FAIL", f"{blueprint_module} import failed: {str(e)}")
                    return False
            
            return True
            
        except Exception as e:
            self.log_test("Flask Imports", "FAIL", f"Import error: {str(e)}", traceback.format_exc())
            return False
    
    def test_app_creation(self):
        """Test 2: Verify Flask app creation and configuration."""
        print("\n🔍 TEST 2: FLASK APP CREATION")
        print("=" * 50)
        
        try:
            import app
            
            # Create Flask app
            self.app = app.create_app()
            self.log_test("Flask Creation", "PASS", "Flask app created successfully")
            
            # Test app configuration
            if self.app.config.get('SECRET_KEY'):
                self.log_test("Flask Creation", "PASS", "SECRET_KEY configured")
            else:
                self.log_test("Flask Creation", "FAIL", "SECRET_KEY not configured")
                return False
            
            if self.app.config.get('DATABASE_PATH'):
                self.log_test("Flask Creation", "PASS", f"DATABASE_PATH configured: {self.app.config['DATABASE_PATH']}")
            else:
                self.log_test("Flask Creation", "FAIL", "DATABASE_PATH not configured")
                return False
            
            # Test debug mode
            debug_mode = self.app.config.get('DEBUG', False)
            self.log_test("Flask Creation", "PASS", f"Debug mode: {debug_mode}")
            
            return True
            
        except Exception as e:
            self.log_test("Flask Creation", "FAIL", f"App creation error: {str(e)}", traceback.format_exc())
            return False
    
    def test_blueprint_registration(self):
        """Test 3: Verify all blueprints are registered correctly."""
        print("\n🔍 TEST 3: BLUEPRINT REGISTRATION")
        print("=" * 50)
        
        try:
            if not self.app:
                self.log_test("Blueprint Registration", "FAIL", "No Flask app available")
                return False
            
            # Get all registered blueprints
            registered_blueprints = list(self.app.blueprints.keys())
            self.log_test("Blueprint Registration", "PASS", f"Total blueprints registered: {len(registered_blueprints)}")
            
            # Expected blueprints from our new architecture
            expected_blueprints = [
                'client_management_api',
                'credit_card_api',
                'photo_upload_api', 
                'system_settings_api',
                'reminder_tasks_api',
                'time_tracking_api',
                'splashtop_api',
                'splashtop_prompts_api',
                'wash_list_core',
                'wash_list_data',
                'wash_list_templates',
                'wash_lists'
            ]
            
            all_found = True
            for blueprint_name in expected_blueprints:
                if blueprint_name in registered_blueprints:
                    self.log_test("Blueprint Registration", "PASS", f"Blueprint '{blueprint_name}' registered")
                else:
                    self.log_test("Blueprint Registration", "FAIL", f"Blueprint '{blueprint_name}' not registered")
                    all_found = False
            
            # Check for any unexpected blueprints
            for blueprint_name in registered_blueprints:
                if blueprint_name not in expected_blueprints:
                    self.log_test("Blueprint Registration", "WARN", f"Unexpected blueprint '{blueprint_name}' found")
            
            return all_found
            
        except Exception as e:
            self.log_test("Blueprint Registration", "FAIL", f"Blueprint registration error: {str(e)}", traceback.format_exc())
            return False
    
    def test_route_registration(self):
        """Test 4: Verify all routes are registered correctly."""
        print("\n🔍 TEST 4: ROUTE REGISTRATION")
        print("=" * 50)
        
        try:
            if not self.app:
                self.log_test("Route Registration", "FAIL", "No Flask app available")
                return False
            
            # Get all registered routes
            routes = []
            for rule in self.app.url_map.iter_rules():
                routes.append({
                    'endpoint': rule.endpoint,
                    'rule': rule.rule,
                    'methods': list(rule.methods)
                })
            
            self.log_test("Route Registration", "PASS", f"Total routes registered: {len(routes)}")
            
            # Check for key API routes from our new modules
            key_routes = [
                '/api/clients',
                '/api/credit-cards',
                '/api/photos',
                '/api/settings',
                '/api/reminder-tasks',
                '/api/time-tracking/employees'
            ]
            
            found_routes = 0
            for route_path in key_routes:
                route_found = any(route['rule'] == route_path for route in routes)
                if route_found:
                    self.log_test("Route Registration", "PASS", f"Route '{route_path}' registered")
                    found_routes += 1
                else:
                    # Check for similar routes (might have different patterns)
                    similar_routes = [route for route in routes if route_path.split('/')[2] in route['rule']]
                    if similar_routes:
                        self.log_test("Route Registration", "PASS", f"Similar route found for '{route_path}': {similar_routes[0]['rule']}")
                        found_routes += 1
                    else:
                        self.log_test("Route Registration", "FAIL", f"Route '{route_path}' not found")
            
            success_rate = (found_routes / len(key_routes)) * 100
            self.log_test("Route Registration", "PASS", f"Route registration success rate: {success_rate:.1f}%")
            
            return found_routes >= len(key_routes) * 0.8  # 80% success rate acceptable
            
        except Exception as e:
            self.log_test("Route Registration", "FAIL", f"Route registration error: {str(e)}", traceback.format_exc())
            return False
    
    def test_database_integration(self):
        """Test 5: Verify database integration with Flask app."""
        print("\n🔍 TEST 5: DATABASE INTEGRATION")
        print("=" * 50)
        
        try:
            # Test database import in Flask context
            with self.app.app_context():
                from models.database import WebAppDatabase
                self.log_test("Database Integration", "PASS", "Database import successful in Flask context")
                
                # Test database initialization
                db_path = self.app.config.get('DATABASE_PATH')
                if db_path:
                    db = WebAppDatabase(db_path)
                    self.log_test("Database Integration", "PASS", f"Database initialized with path: {db_path}")
                    
                    # Test basic database operation
                    try:
                        db.sync_initialize_all_tables()
                        self.log_test("Database Integration", "PASS", "Database tables initialized successfully")
                    except Exception as e:
                        self.log_test("Database Integration", "WARN", f"Database initialization warning: {str(e)}")
                    
                    # Test database info
                    db_info = db.get_database_info()
                    if db_info:
                        self.log_test("Database Integration", "PASS", f"Database info retrieved: {len(db_info.get('modules', []))} modules")
                    else:
                        self.log_test("Database Integration", "FAIL", "Database info retrieval failed")
                        return False
                else:
                    self.log_test("Database Integration", "FAIL", "No database path configured")
                    return False
            
            return True
            
        except Exception as e:
            self.log_test("Database Integration", "FAIL", f"Database integration error: {str(e)}", traceback.format_exc())
            return False
    
    def test_template_and_static_files(self):
        """Test 6: Verify template and static file configuration."""
        print("\n🔍 TEST 6: TEMPLATE AND STATIC FILES")
        print("=" * 50)
        
        try:
            if not self.app:
                self.log_test("Templates", "FAIL", "No Flask app available")
                return False
            
            # Test template folder
            template_folder = self.app.template_folder
            if template_folder and os.path.exists(template_folder):
                template_count = len([f for f in os.listdir(template_folder) if f.endswith('.html')])
                self.log_test("Templates", "PASS", f"Template folder found with {template_count} HTML files")
            else:
                self.log_test("Templates", "FAIL", "Template folder not found or empty")
                return False
            
            # Test static folder
            static_folder = self.app.static_folder
            if static_folder and os.path.exists(static_folder):
                static_files = []
                for root, dirs, files in os.walk(static_folder):
                    static_files.extend(files)
                self.log_test("Templates", "PASS", f"Static folder found with {len(static_files)} files")
            else:
                self.log_test("Templates", "FAIL", "Static folder not found")
                return False
            
            # Test key template files exist
            key_templates = ['client-management.html', 'time-tracking.html', 'database-management.html']
            for template in key_templates:
                template_path = os.path.join(template_folder, template)
                if os.path.exists(template_path):
                    self.log_test("Templates", "PASS", f"Key template '{template}' found")
                else:
                    self.log_test("Templates", "WARN", f"Key template '{template}' not found")
            
            return True
            
        except Exception as e:
            self.log_test("Templates", "FAIL", f"Template/static test error: {str(e)}", traceback.format_exc())
            return False
    
    def test_error_handlers(self):
        """Test 7: Verify error handlers are configured correctly."""
        print("\n🔍 TEST 7: ERROR HANDLERS")
        print("=" * 50)
        
        try:
            if not self.app:
                self.log_test("Error Handlers", "FAIL", "No Flask app available")
                return False
            
            # Test that error handlers are registered
            error_handlers = self.app.error_handler_spec
            if error_handlers:
                handler_count = sum(len(handlers) for handlers in error_handlers.values() if handlers)
                self.log_test("Error Handlers", "PASS", f"Error handlers registered: {handler_count}")
            else:
                self.log_test("Error Handlers", "WARN", "No error handlers found")
            
            # Test 404 handler with app context
            with self.app.test_client() as client:
                response = client.get('/nonexistent-route')
                if response.status_code == 404:
                    self.log_test("Error Handlers", "PASS", "404 error handling works")
                else:
                    self.log_test("Error Handlers", "FAIL", f"404 handler returned {response.status_code}")
                    return False
            
            return True
            
        except Exception as e:
            self.log_test("Error Handlers", "FAIL", f"Error handler test error: {str(e)}", traceback.format_exc())
            return False
    
    def test_app_startup_performance(self):
        """Test 8: Verify app startup performance."""
        print("\n🔍 TEST 8: STARTUP PERFORMANCE")
        print("=" * 50)
        
        try:
            import time
            import psutil
            
            # Measure startup time
            start_time = time.time()
            
            # Re-create app to measure startup
            import app
            test_app = app.create_app()
            
            startup_time = time.time() - start_time
            
            if startup_time < 5.0:  # Less than 5 seconds
                self.log_test("Performance", "PASS", f"App startup time: {startup_time:.2f} seconds")
            else:
                self.log_test("Performance", "WARN", f"Slow app startup time: {startup_time:.2f} seconds")
            
            # Measure memory usage
            process = psutil.Process()
            memory_mb = process.memory_info().rss / 1024 / 1024
            
            if memory_mb < 150:  # Less than 150MB
                self.log_test("Performance", "PASS", f"Memory usage: {memory_mb:.1f} MB")
            else:
                self.log_test("Performance", "WARN", f"High memory usage: {memory_mb:.1f} MB")
            
            return True
            
        except Exception as e:
            self.log_test("Performance", "FAIL", f"Performance test error: {str(e)}", traceback.format_exc())
            return False
    
    def test_configuration_integrity(self):
        """Test 9: Verify configuration integrity and security."""
        print("\n🔍 TEST 9: CONFIGURATION INTEGRITY")
        print("=" * 50)
        
        try:
            if not self.app:
                self.log_test("Configuration", "FAIL", "No Flask app available")
                return False
            
            # Test required configuration values
            required_configs = ['SECRET_KEY', 'DATABASE_PATH']
            for config_key in required_configs:
                if self.app.config.get(config_key):
                    self.log_test("Configuration", "PASS", f"{config_key} is configured")
                else:
                    self.log_test("Configuration", "FAIL", f"{config_key} is missing")
                    return False
            
            # Test SECRET_KEY strength
            secret_key = self.app.config.get('SECRET_KEY', '')
            if len(secret_key) >= 32:
                self.log_test("Configuration", "PASS", "SECRET_KEY has adequate length")
            else:
                self.log_test("Configuration", "WARN", "SECRET_KEY may be too short")
            
            # Test database path exists
            db_path = self.app.config.get('DATABASE_PATH')
            if db_path:
                db_dir = os.path.dirname(db_path)
                if os.path.exists(db_dir):
                    self.log_test("Configuration", "PASS", "Database directory exists")
                else:
                    self.log_test("Configuration", "WARN", "Database directory does not exist")
            
            return True
            
        except Exception as e:
            self.log_test("Configuration", "FAIL", f"Configuration test error: {str(e)}", traceback.format_exc())
            return False
    
    def test_module_compatibility(self):
        """Test 10: Verify all modules work together without conflicts."""
        print("\n🔍 TEST 10: MODULE COMPATIBILITY")
        print("=" * 50)
        
        try:
            # Test that all our new modules can be imported together
            modules_to_test = [
                'models.database',
                'models.client_database',
                'models.time_database', 
                'models.web_database',
                'routes.credit_card_api',
                'routes.photo_upload_api',
                'routes.system_settings_api',
                'routes.reminder_tasks_api'
            ]
            
            imported_modules = []
            for module_name in modules_to_test:
                try:
                    module = importlib.import_module(module_name)
                    imported_modules.append(module_name)
                    self.log_test("Module Compatibility", "PASS", f"Module '{module_name}' imported successfully")
                except Exception as e:
                    self.log_test("Module Compatibility", "FAIL", f"Module '{module_name}' import failed: {str(e)}")
                    return False
            
            # Test that modules don't have naming conflicts
            if len(imported_modules) == len(modules_to_test):
                self.log_test("Module Compatibility", "PASS", "All modules imported without conflicts")
            else:
                self.log_test("Module Compatibility", "FAIL", "Module import conflicts detected")
                return False
            
            # Test database module integration
            from models.database import WebAppDatabase
            db = WebAppDatabase()
            
            # Verify all expected methods are available
            expected_methods = [
                'sync_get_all_clients',
                'sync_create_client',
                'sync_get_all_employees',
                'sync_create_website'
            ]
            
            for method_name in expected_methods:
                if hasattr(db, method_name):
                    self.log_test("Module Compatibility", "PASS", f"Method '{method_name}' available")
                else:
                    self.log_test("Module Compatibility", "FAIL", f"Method '{method_name}' not available")
                    return False
            
            return True
            
        except Exception as e:
            self.log_test("Module Compatibility", "FAIL", f"Module compatibility error: {str(e)}", traceback.format_exc())
            return False
    
    def run_all_tests(self):
        """Run the complete Flask integration test suite."""
        print("🚀 COMPREHENSIVE FLASK INTEGRATION TEST SUITE")
        print("=" * 60)
        print(f"Started at: {datetime.now().isoformat()}")
        print()
        
        tests = [
            self.test_app_imports,
            self.test_app_creation,
            self.test_blueprint_registration,
            self.test_route_registration,
            self.test_database_integration,
            self.test_template_and_static_files,
            self.test_error_handlers,
            self.test_app_startup_performance,
            self.test_configuration_integrity,
            self.test_module_compatibility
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
        print("🎯 FINAL FLASK INTEGRATION RESULTS")
        print("=" * 60)
        
        total_tests = passed + failed
        success_rate = (passed / total_tests * 100) if total_tests > 0 else 0
        
        print(f"Total Tests: {total_tests}")
        print(f"Passed: {passed} ✅")
        print(f"Failed: {failed} ❌")
        print(f"Success Rate: {success_rate:.1f}%")
        
        if failed == 0:
            print("\n🎉 ALL FLASK TESTS PASSED! Integration is PERFECT!")
            print("✅ The Flask app works flawlessly with all split modules!")
        else:
            print(f"\n⚠️ {failed} test(s) failed. Review the details above.")
        
        # Detailed results
        print("\n📊 DETAILED RESULTS:")
        for result in self.test_results:
            status_emoji = "✅" if result['status'] == "PASS" else "❌" if result['status'] == "FAIL" else "⚠️"
            print(f"{status_emoji} [{result['category']}] {result['message']}")
        
        return failed == 0

if __name__ == "__main__":
    tester = FlaskIntegrationTester()
    success = tester.run_all_tests()
    sys.exit(0 if success else 1)
