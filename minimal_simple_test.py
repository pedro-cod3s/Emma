#!/usr/bin/env python3
"""
Minimal test for simple app
"""

import requests
import time

def test_minimal():
    """Test minimal functionality"""
    print("Testing minimal simple app...")
    
    base_url = "http://localhost:8000"
    
    try:
        # Start conversation
        print("1. Starting conversation...")
        start_response = requests.post(f"{base_url}/start", json={
            "user_id": "minimal_test",
            "language": "en"
        })
        
        print(f"Status: {start_response.status_code}")
        if start_response.status_code == 200:
            data = start_response.json()
            print(f"SUCCESS: {data.get('conversation_id', 'No ID')}")
            return data.get('conversation_id')
        else:
            print(f"ERROR: {start_response.text}")
            return None
            
    except Exception as e:
        print(f"ERROR: {e}")
        return None

if __name__ == "__main__":
    test_minimal()
