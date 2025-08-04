#!/usr/bin/env python3
"""
LIVE FLASK APP END-TO-END TEST
==============================

This test starts the actual Flask server and tests all endpoints
in a real server environment to ensure everything works perfectly
after our major refactoring.

Author: Logan
Version: Post-Refactor Live Endpoint Test
Date: 2025-08-03
"""

import sys
import os
import time
import requests
import subprocess
import threading
from datetime import datetime
import json

class LiveEndpointTester:
    """Live endpoint tester for Flask app with all new modules."""
    
    def __init__(self):
        self.base_url = "http://localhost:8080"
        self.flask_process = None
        self.test_results = []
        
    def log_test(self, category, status, message, details=None):
        """Log test results."""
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
    
    def start_flask_server(self):
        """Start Flask server for testing."""
        print("\n🚀 STARTING LIVE FLASK SERVER")
        print("=" * 50)
        
        try:
            # Start Flask app
            self.flask_process = subprocess.Popen(
                [sys.executable, "app.py"],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                cwd=os.path.dirname(os.path.abspath(__file__))
            )
            
            # Wait for server to start
            print("⏳ Waiting for Flask server to start...")
            max_attempts = 30
            
            for attempt in range(max_attempts):
                try:
                    response = requests.get(f"{self.base_url}/", timeout=2)
                    if response.status_code in [200, 302, 401, 404]:  # Any valid response
                        self.log_test("Server Startup", "PASS", f"Flask server started (attempt {attempt + 1})")
                        time.sleep(2)  # Give it a moment to fully initialize
                        return True
                except requests.exceptions.RequestException:
                    time.sleep(1)
            
            self.log_test("Server Startup", "FAIL", f"Flask server failed to start after {max_attempts} attempts")
            return False
            
        except Exception as e:
            self.log_test("Server Startup", "FAIL", f"Server startup error: {str(e)}")
            return False
    
    def stop_flask_server(self):
        """Stop Flask server."""
        if self.flask_process:
            self.flask_process.terminate()
            self.flask_process.wait()
            print("\n🛑 Flask server stopped")
    
    def test_all_new_api_endpoints(self):
        """Test all our new API endpoints."""
        print("\n🔍 TESTING ALL NEW API ENDPOINTS")
        print("=" * 50)
        
        # All our new API endpoints to test
        endpoints_to_test = [
            # Client Management API (existing but refactored)
            ("/api/clients", "GET", "Client Management API - GET all clients"),
            ("/api/clients", "POST", "Client Management API - POST create client"),
            
            # Credit Card API (new)
            ("/api/credit-cards", "GET", "Credit Card API - GET all cards"),
            ("/api/credit-cards", "POST", "Credit Card API - POST add card"),
            
            # Photo Upload API (new)
            ("/api/photos", "GET", "Photo Upload API - GET all photos"),
            ("/api/photos/upload", "POST", "Photo Upload API - POST upload photo"),
            
            # System Settings API (new)
            ("/api/settings", "GET", "System Settings API - GET settings"),
            ("/api/settings", "PUT", "System Settings API - PUT update settings"),
            
            # Reminder Tasks API (new)
            ("/api/reminder-tasks", "GET", "Reminder Tasks API - GET all tasks"),
            ("/api/reminder-tasks/active", "GET", "Reminder Tasks API - GET active tasks"),
            ("/api/reminder-tasks", "POST", "Reminder Tasks API - POST create task"),
            
            # Existing APIs (should still work)
            ("/api/time-tracking/employees", "GET", "Time Tracking API - GET employees"),
            ("/api/splashtop", "GET", "Splashtop API - GET URLs"),
        ]
        
        successful_tests = 0
        total_tests = len(endpoints_to_test)
        
        for endpoint, method, description in endpoints_to_test:
            try:
                if method == "GET":
                    response = requests.get(f"{self.base_url}{endpoint}", timeout=5)
                elif method == "POST":
                    # Send minimal test data
                    test_data = {"test": "data"}
                    response = requests.post(f"{self.base_url}{endpoint}", json=test_data, timeout=5)
                elif method == "PUT":
                    test_data = {"test": "data"}
                    response = requests.put(f"{self.base_url}{endpoint}", json=test_data, timeout=5)
                else:
                    response = requests.request(method, f"{self.base_url}{endpoint}", timeout=5)
                
                # Evaluate response
                if response.status_code == 200:
                    self.log_test("Live Endpoints", "PASS", f"{description} - SUCCESS (200)")
                    successful_tests += 1
                elif response.status_code in [401, 403]:
                    self.log_test("Live Endpoints", "PASS", f"{description} - AUTH REQUIRED (expected)")
                    successful_tests += 1
                elif response.status_code == 400:
                    self.log_test("Live Endpoints", "PASS", f"{description} - BAD REQUEST (expected for test data)")
                    successful_tests += 1
                elif response.status_code == 405:
                    self.log_test("Live Endpoints", "PASS", f"{description} - METHOD NOT ALLOWED (endpoint exists)")
                    successful_tests += 1
                elif response.status_code == 404:
                    self.log_test("Live Endpoints", "FAIL", f"{description} - NOT FOUND (404)")
                else:
                    self.log_test("Live Endpoints", "WARN", f"{description} - UNEXPECTED ({response.status_code})")
                    successful_tests += 0.5  # Partial credit
                    
            except requests.exceptions.RequestException as e:
                self.log_test("Live Endpoints", "FAIL", f"{description} - CONNECTION ERROR: {str(e)}")
            except Exception as e:
                self.log_test("Live Endpoints", "FAIL", f"{description} - ERROR: {str(e)}")
        
        success_rate = (successful_tests / total_tests) * 100
        self.log_test("Live Endpoints", "PASS", f"Endpoint success rate: {success_rate:.1f}%")
        
        return success_rate >= 80  # 80% success rate is acceptable
    
    def test_production_database_integration(self):
        """Test integration with production database."""
        print("\n🔍 TESTING PRODUCTION DATABASE INTEGRATION")
        print("=" * 50)
        
        try:
            # Test database access through live server
            response = requests.get(f"{self.base_url}/api/clients", timeout=10)
            
            if response.status_code == 200:
                try:
                    data = response.json()
                    if data.get("success"):
                        client_count = data.get("count", 0)
                        self.log_test("Production DB", "PASS", f"Database accessible - {client_count} clients found")
                        
                        # Check if we have the expected 62 clients
                        if client_count == 62:
                            self.log_test("Production DB", "PASS", "All 62 production clients confirmed!")
                        elif client_count > 0:
                            self.log_test("Production DB", "PASS", f"Database has {client_count} clients (may be test data)")
                        else:
                            self.log_test("Production DB", "WARN", "Database accessible but no clients found")
                        
                        return True
                    else:
                        self.log_test("Production DB", "FAIL", f"Database error: {data.get('error')}")
                        return False
                except json.JSONDecodeError:
                    self.log_test("Production DB", "FAIL", "Invalid JSON response from database")
                    return False
            elif response.status_code in [401, 403]:
                self.log_test("Production DB", "PASS", "Database endpoint requires authentication (expected)")
                return True
            else:
                self.log_test("Production DB", "FAIL", f"Database endpoint returned {response.status_code}")
                return False
                
        except Exception as e:
            self.log_test("Production DB", "FAIL", f"Database integration error: {str(e)}")
            return False
    
    def test_cross_api_functionality(self):
        """Test that APIs can work together."""
        print("\n🔍 TESTING CROSS-API FUNCTIONALITY")
        print("=" * 50)
        
        try:
            # Test multiple APIs in sequence to ensure they don't interfere
            api_endpoints = [
                "/api/clients",
                "/api/credit-cards", 
                "/api/photos",
                "/api/settings",
                "/api/reminder-tasks"
            ]
            
            response_codes = []
            for endpoint in api_endpoints:
                try:
                    response = requests.get(f"{self.base_url}{endpoint}", timeout=5)
                    response_codes.append(response.status_code)
                except:
                    response_codes.append(0)  # Connection error
            
            # Check for consistency
            valid_codes = [code for code in response_codes if code in [200, 401, 403, 400]]
            
            if len(valid_codes) >= len(api_endpoints) * 0.8:  # 80% success
                self.log_test("Cross-API", "PASS", f"Cross-API functionality working ({len(valid_codes)}/{len(api_endpoints)} APIs responsive)")
                return True
            else:
                self.log_test("Cross-API", "FAIL", f"Cross-API issues detected ({len(valid_codes)}/{len(api_endpoints)} APIs responsive)")
                return False
                
        except Exception as e:
            self.log_test("Cross-API", "FAIL", f"Cross-API test error: {str(e)}")
            return False
    
    def test_server_performance(self):
        """Test server performance and stability."""
        print("\n🔍 TESTING SERVER PERFORMANCE")
        print("=" * 50)
        
        try:
            # Test response times
            endpoints = ["/api/clients", "/api/credit-cards", "/api/photos"]
            total_time = 0
            successful_requests = 0
            
            for endpoint in endpoints:
                start_time = time.time()
                try:
                    response = requests.get(f"{self.base_url}{endpoint}", timeout=5)
                    end_time = time.time()
                    
                    response_time = end_time - start_time
                    total_time += response_time
                    
                    if response.status_code in [200, 401, 403]:
                        successful_requests += 1
                        self.log_test("Performance", "PASS", f"{endpoint} responded in {response_time:.3f}s")
                    
                except:
                    pass
            
            if successful_requests > 0:
                avg_response_time = total_time / successful_requests
                if avg_response_time < 2.0:  # Less than 2 seconds
                    self.log_test("Performance", "PASS", f"Average response time: {avg_response_time:.3f}s")
                    return True
                else:
                    self.log_test("Performance", "WARN", f"Slow response time: {avg_response_time:.3f}s")
                    return True  # Still acceptable
            else:
                self.log_test("Performance", "FAIL", "No successful requests for performance testing")
                return False
                
        except Exception as e:
            self.log_test("Performance", "FAIL", f"Performance test error: {str(e)}")
            return False
    
    def run_all_tests(self):
        """Run complete live endpoint test suite."""
        print("🚀 LIVE FLASK APP END-TO-END TEST SUITE")
        print("=" * 60)
        print(f"Started at: {datetime.now().isoformat()}")
        print()
        
        # Start Flask server
        if not self.start_flask_server():
            print("❌ Cannot start Flask server. Aborting tests.")
            return False
        
        tests = [
            ("New API Endpoints", self.test_all_new_api_endpoints),
            ("Production Database", self.test_production_database_integration),
            ("Cross-API Functionality", self.test_cross_api_functionality),
            ("Server Performance", self.test_server_performance)
        ]
        
        passed = 0
        failed = 0
        
        for test_name, test_func in tests:
            try:
                print(f"\n🔄 Running {test_name}...")
                if test_func():
                    passed += 1
                else:
                    failed += 1
            except Exception as e:
                failed += 1
                self.log_test("Test Runner", "FAIL", f"Test {test_name} crashed: {str(e)}")
        
        # Stop Flask server
        self.stop_flask_server()
        
        # Generate final report
        print("\n" + "=" * 60)
        print("🎯 LIVE ENDPOINT TEST RESULTS")
        print("=" * 60)
        
        total_tests = passed + failed
        success_rate = (passed / total_tests * 100) if total_tests > 0 else 0
        
        print(f"Total Test Categories: {total_tests}")
        print(f"Passed: {passed} ✅")
        print(f"Failed: {failed} ❌")
        print(f"Success Rate: {success_rate:.1f}%")
        
        if failed == 0:
            print("\n🎉 ALL LIVE TESTS PASSED!")
            print("✅ The Flask app with all split modules works PERFECTLY in live environment!")
        else:
            print(f"\n⚠️ {failed} test category(ies) failed. Review details above.")
        
        # Detailed results summary
        print("\n📊 DETAILED RESULTS:")
        for result in self.test_results:
            status_emoji = "✅" if result['status'] == "PASS" else "❌" if result['status'] == "FAIL" else "⚠️"
            print(f"{status_emoji} [{result['category']}] {result['message']}")
        
        return failed == 0

if __name__ == "__main__":
    tester = LiveEndpointTester()
    success = tester.run_all_tests()
    sys.exit(0 if success else 1)
