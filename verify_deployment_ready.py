#!/usr/bin/env python3
"""
Pre-Deployment Comprehensive Test
=================================

Verify the Discord Wash Bot is ready for DigitalOcean deployment.
Tests all critical functionality with dynamic paths.
"""

import os
import sys
import sqlite3
import subprocess
import time
import requests
from pathlib import Path
from datetime import datetime

class DeploymentReadinessTest:
    """Comprehensive deployment readiness testing."""
    
    def __init__(self):
        self.project_root = Path(__file__).parent.absolute()
        self.test_results = {}
        self.flask_process = None
        
    def run_all_tests(self):
        """Run all deployment readiness tests."""
        
        print("🚀 DEPLOYMENT READINESS TEST")
        print("=" * 50)
        print(f"Project Root: {self.project_root}")
        print(f"Test Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print()
        
        tests = [
            ("Dynamic Path Resolution", self.test_dynamic_paths),
            ("Database Connectivity", self.test_database_connectivity),
            ("Module Import Tests", self.test_module_imports),
            ("Flask Application Startup", self.test_flask_startup),
            ("Web Interface Accessibility", self.test_web_interface),
            ("Authentication System", self.test_authentication),
            ("Database Operations", self.test_database_operations),
            ("Splashtop Functionality", self.test_splashtop_functionality),
            ("Cross-Platform Compatibility", self.test_cross_platform)
        ]
        
        for test_name, test_func in tests:
            print(f"🔍 Running: {test_name}")
            try:
                result = test_func()
                self.test_results[test_name] = result
                status = "✅ PASS" if result else "❌ FAIL"
                print(f"   {status}")
            except Exception as e:
                self.test_results[test_name] = False
                print(f"   ❌ FAIL: {e}")
            print()
        
        self.generate_final_report()
        return all(self.test_results.values())
    
    def test_dynamic_paths(self):
        """Test that all paths are now dynamic and resolve correctly."""
        
        # Test database path resolution
        from webapp_config import DATABASE_PATH
        db_path = Path(DATABASE_PATH)
        
        if not db_path.is_absolute():
            print(f"   ⚠️  Database path not absolute: {DATABASE_PATH}")
            return False
        
        if not db_path.exists():
            print(f"   ⚠️  Database file not found: {DATABASE_PATH}")
            return False
        
        # Test that path is project-relative
        if str(self.project_root) not in str(db_path):
            print(f"   ⚠️  Database path not project-relative: {DATABASE_PATH}")
            return False
        
        print(f"   ✅ Database path: {DATABASE_PATH}")
        return True
    
    def test_database_connectivity(self):
        """Test database connection and basic operations."""
        
        try:
            from webapp_config import DATABASE_PATH
            
            conn = sqlite3.connect(DATABASE_PATH)
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            
            # Test basic queries
            cursor.execute("SELECT COUNT(*) as count FROM client_master")
            client_count = cursor.fetchone()['count']
            
            cursor.execute("SELECT COUNT(*) as count FROM web_users")
            user_count = cursor.fetchone()['count']
            
            cursor.execute("SELECT COUNT(*) as count FROM client_master WHERE splashtop_url IS NOT NULL AND splashtop_url != ''")
            splashtop_count = cursor.fetchone()['count']
            
            conn.close()
            
            print(f"   ✅ Clients: {client_count}")
            print(f"   ✅ Users: {user_count}")
            print(f"   ✅ Splashtop URLs: {splashtop_count}")
            
            return client_count > 0 and user_count > 0 and splashtop_count > 0
            
        except Exception as e:
            print(f"   ❌ Database error: {e}")
            return False
    
    def test_module_imports(self):
        """Test that all critical modules can be imported."""
        
        critical_modules = [
            'models.database',
            'models.client_database_unified',
            'models.user',
            'routes.auth',
            'routes.dashboard',
            'routes.clients',
            'routes.splashtop',
            'webapp_config'
        ]
        
        import_failures = []
        
        for module_name in critical_modules:
            try:
                __import__(module_name)
                print(f"   ✅ {module_name}")
            except Exception as e:
                print(f"   ❌ {module_name}: {e}")
                import_failures.append(module_name)
        
        return len(import_failures) == 0
    
    def test_flask_startup(self):
        """Test Flask application can start successfully."""
        
        try:
            # Import Flask app
            from app import app
            
            # Test app configuration
            if not app.config.get('SECRET_KEY'):
                print("   ⚠️  No SECRET_KEY configured")
                return False
            
            # Test database initialization
            if not hasattr(app, 'db'):
                print("   ⚠️  Database not initialized")
                return False
            
            print("   ✅ Flask app configured")
            print("   ✅ Database initialized")
            return True
            
        except Exception as e:
            print(f"   ❌ Flask startup error: {e}")
            return False
    
    def test_web_interface(self):
        """Test web interface accessibility."""
        
        try:
            # Start Flask app in background
            import subprocess
            import time
            
            self.flask_process = subprocess.Popen(
                [sys.executable, 'app.py'],
                cwd=str(self.project_root),
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE
            )
            
            # Wait for startup
            time.sleep(3)
            
            # Test if server is responding
            try:
                response = requests.get('http://localhost:8080', timeout=5)
                if response.status_code in [200, 302]:  # 302 = redirect to login
                    print("   ✅ Web server responding")
                    return True
                else:
                    print(f"   ⚠️  Unexpected status code: {response.status_code}")
                    return False
            except requests.exceptions.RequestException as e:
                print(f"   ❌ Web server not accessible: {e}")
                return False
                
        except Exception as e:
            print(f"   ❌ Web interface test error: {e}")
            return False
        finally:
            # Clean up Flask process
            if self.flask_process:
                self.flask_process.terminate()
                self.flask_process.wait()
    
    def test_authentication(self):
        """Test authentication system."""
        
        try:
            from models.user import UserManager
            from webapp_config import DATABASE_PATH
            
            # Create UserManager instance
            user_manager = UserManager(DATABASE_PATH)
            
            # Test username validation
            valid_username = user_manager.is_valid_username('whenthepawn24')
            invalid_username = user_manager.is_valid_username('invalid@user')
            
            if not valid_username:
                print("   ⚠️  Valid username rejected")
                return False
            
            if invalid_username:
                print("   ⚠️  Invalid username accepted")
                return False
            
            print("   ✅ Username validation working")
            return True
            
        except Exception as e:
            print(f"   ❌ Authentication test error: {e}")
            return False
    
    def test_database_operations(self):
        """Test database operations work correctly."""
        
        try:
            from models.database import WebAppDatabase
            
            # Initialize database
            db = WebAppDatabase()
            
            # Test client operations
            available_clients = db.sync_get_available_clients_grouped()
            if not isinstance(available_clients, dict):
                print("   ⚠️  Available clients query failed")
                return False
            
            # Test user operations - simplified test
            try:
                # Just test that we can access the database
                db.db_path
                print("   ✅ Database access working")
            except Exception as e:
                print(f"   ⚠️  Database access failed: {e}")
                return False
            
            total_clients = sum(len(clients) for clients in available_clients.values())
            print(f"   ✅ Available clients: {total_clients}")
            print("   ✅ Database operations working")
            return True
            
        except Exception as e:
            print(f"   ❌ Database operations error: {e}")
            return False
    
    def test_splashtop_functionality(self):
        """Test Splashtop functionality."""
        
        try:
            from webapp_config import DATABASE_PATH
            
            conn = sqlite3.connect(DATABASE_PATH)
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            
            # Test Splashtop URL linkage
            cursor.execute("""
                SELECT COUNT(*) as count
                FROM clients c
                JOIN client_master cm ON c.splashtop_computer_id = cm.id
                WHERE cm.splashtop_url IS NOT NULL AND cm.splashtop_url != ''
            """)
            
            linked_count = cursor.fetchone()['count']
            conn.close()
            
            if linked_count == 0:
                print("   ⚠️  No Splashtop links found")
                return False
            
            print(f"   ✅ Splashtop links: {linked_count}")
            return True
            
        except Exception as e:
            print(f"   ❌ Splashtop test error: {e}")
            return False
    
    def test_cross_platform(self):
        """Test cross-platform compatibility indicators."""
        
        try:
            # Test pathlib usage
            from webapp_config import DATABASE_PATH
            db_path = Path(DATABASE_PATH)
            
            # Should work on any platform
            if not db_path.exists():
                print("   ⚠️  Path resolution failed")
                return False
            
            # Test path separators are normalized
            path_str = str(db_path)
            if '\\' in path_str and os.name != 'nt':
                print("   ⚠️  Windows path separators on non-Windows")
                return False
            
            print("   ✅ Cross-platform path handling")
            return True
            
        except Exception as e:
            print(f"   ❌ Cross-platform test error: {e}")
            return False
    
    def generate_final_report(self):
        """Generate final deployment readiness report."""
        
        print("\n" + "=" * 50)
        print("🎯 DEPLOYMENT READINESS REPORT")
        print("=" * 50)
        
        passed = sum(1 for result in self.test_results.values() if result)
        total = len(self.test_results)
        
        print(f"Tests Passed: {passed}/{total}")
        print(f"Success Rate: {(passed/total)*100:.1f}%")
        print()
        
        if passed == total:
            print("🎉 ALL TESTS PASSED!")
            print("✅ Ready for DigitalOcean deployment")
            print()
            print("🚀 NEXT STEPS:")
            print("1. Create deployment archive")
            print("2. Upload to DigitalOcean")
            print("3. Configure Linux environment")
            print("4. Test production deployment")
        else:
            print("⚠️  SOME TESTS FAILED!")
            print("❌ NOT ready for deployment")
            print()
            print("🔧 FAILED TESTS:")
            for test_name, result in self.test_results.items():
                if not result:
                    print(f"   - {test_name}")
        
        return passed == total

def main():
    """Run deployment readiness test."""
    
    tester = DeploymentReadinessTest()
    success = tester.run_all_tests()
    
    sys.exit(0 if success else 1)

if __name__ == "__main__":
    main()
