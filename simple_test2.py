#!/usr/bin/env python3
"""
Simple test for multi-information handling
"""

import requests
import json

def test_simple():
    """Simple test"""
    print("Testing Multi-Information Handling")
    print("=" * 40)
    
    base_url = "http://localhost:8000"
    
    try:
        # Start conversation
        print("1. Starting conversation...")
        start_response = requests.post(f"{base_url}/start", json={
            "user_id": "test_user",
            "language": "en"
        })
        
        if start_response.status_code != 200:
            print(f"ERROR: Failed to start conversation: {start_response.text}")
            return False
            
        conversation_data = start_response.json()
        conversation_id = conversation_data["conversation_id"]
        print(f"SUCCESS: Conversation started with ID: {conversation_id}")
        
        # Test message with multiple information
        print("\n2. Sending message with multiple information...")
        message = "My name is John Smith, I work in Marketing, my email is john@company.com, and last Tuesday my supervisor Sarah made inappropriate comments."
        
        message_response = requests.post(f"{base_url}/message", json={
            "conversation_id": conversation_id,
            "text": message
        })
        
        if message_response.status_code != 200:
            print(f"ERROR: Failed to send message: {message_response.text}")
            return False
            
        response_data = message_response.json()
        print(f"SUCCESS: Message processed")
        print(f"AI Response: {response_data.get('assistant_message', '')[:200]}...")
        
        # Check progress
        progress = response_data.get("progress", {})
        print(f"Progress: {progress.get('completed', 0)}/{progress.get('total_fields', 0)} fields completed")
        
        print("\nSUCCESS: Test completed!")
        return True
        
    except Exception as e:
        print(f"ERROR: Test failed with error: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    test_simple()
