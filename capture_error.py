#!/usr/bin/env python3
"""
Comprehensive error capture script to debug the 500 error in wash list creation
"""
import requests
import json
import time

def test_wash_list_creation():
    """Test wash list creation and capture exact error details."""
    
    print("=== COMPREHENSIVE WASH LIST ERROR DEBUGGING ===")
    
    base_url = "http://localhost:8080"
    
    # Test data - using real client names that should exist
    test_data = {
        "website_name": "Test Website Debug",
        "client_names": ["Alice Lindsay", "John Smith"]  # Array format as frontend sends
    }
    
    print(f"Testing with data: {test_data}")
    
    try:
        # Test the wash list creation endpoint
        print("\n--- TESTING WASH LIST CREATION ---")
        
        response = requests.post(
            f"{base_url}/api/wash-lists/create",
            json=test_data,
            headers={'Content-Type': 'application/json'},
            timeout=30
        )
        
        print(f"Response Status: {response.status_code}")
        print(f"Response Headers: {dict(response.headers)}")
        
        if response.status_code == 500:
            print("🔥 500 ERROR CAPTURED!")
            print(f"Response Text: {response.text}")
            
            try:
                error_json = response.json()
                print(f"Error JSON: {json.dumps(error_json, indent=2)}")
            except:
                print("No JSON in error response")
        
        elif response.status_code == 200:
            print("✅ SUCCESS!")
            result = response.json()
            print(f"Success Response: {json.dumps(result, indent=2)}")
        
        else:
            print(f"❓ Unexpected Status: {response.status_code}")
            print(f"Response: {response.text}")
    
    except requests.exceptions.RequestException as e:
        print(f"❌ Request Error: {e}")
    
    except Exception as e:
        print(f"💥 Unexpected Error: {e}")
        import traceback
        traceback.print_exc()

def test_individual_endpoints():
    """Test individual endpoints to isolate the issue."""
    
    print("\n=== TESTING INDIVIDUAL ENDPOINTS ===")
    
    base_url = "http://localhost:8080"
    
    # Test get websites
    try:
        print("\n--- Testing /api/wash-lists/get-websites ---")
        response = requests.get(f"{base_url}/api/wash-lists/get-websites")
        print(f"Status: {response.status_code}")
        if response.status_code == 200:
            websites = response.json()
            print(f"Websites: {len(websites)} found")
        else:
            print(f"Error: {response.text}")
    except Exception as e:
        print(f"Error testing websites: {e}")
    
    # Test get splashtop clients
    try:
        print("\n--- Testing /api/wash-lists/splashtop-clients ---")
        response = requests.get(f"{base_url}/api/wash-lists/splashtop-clients")
        print(f"Status: {response.status_code}")
        if response.status_code == 200:
            clients = response.json()
            print(f"Splashtop Clients: {len(clients)} found")
            if clients:
                print(f"Sample client: {clients[0]}")
        else:
            print(f"Error: {response.text}")
    except Exception as e:
        print(f"Error testing splashtop clients: {e}")

if __name__ == "__main__":
    print("Starting comprehensive error debugging...")
    time.sleep(2)  # Give Flask time to start
    
    test_individual_endpoints()
    test_wash_list_creation()
    
    print("\n=== DEBUGGING COMPLETE ===")
