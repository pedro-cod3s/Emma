#!/usr/bin/env python3
"""
Debug test to identify the error
"""

import requests
import json

def debug_test():
    """Debug the message processing"""
    base_url = "http://localhost:8000"
    
    try:
        # Start conversation
        print("1. Starting conversation...")
        start_response = requests.post(f"{base_url}/start", json={
            "user_id": "debug_test",
            "language": "en"
        })
        
        if start_response.status_code != 200:
            print(f"ERROR: Failed to start conversation: {start_response.text}")
            return False
            
        conversation_data = start_response.json()
        conversation_id = conversation_data["conversation_id"]
        print(f"SUCCESS: Conversation started with ID: {conversation_id}")
        
        # Test simple message
        print("\n2. Testing simple message...")
        message_response = requests.post(f"{base_url}/message", json={
            "conversation_id": conversation_id,
            "text": "test"
        })
        
        print(f"Status Code: {message_response.status_code}")
        print(f"Response: {message_response.text}")
        
        return True
        
    except Exception as e:
        print(f"ERROR: Test failed with error: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    debug_test()
