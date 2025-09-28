#!/usr/bin/env python3
"""
Debug the simple app
"""

import requests
import json

def debug_simple_app():
    """Debug the simple app"""
    print("Debugging Simple App")
    print("=" * 30)
    
    base_url = "http://localhost:8000"
    
    try:
        # Start conversation
        print("1. Starting conversation...")
        start_response = requests.post(f"{base_url}/start", json={
            "user_id": "debug_test",
            "language": "en"
        })
        
        print(f"Start Status: {start_response.status_code}")
        if start_response.status_code == 200:
            start_data = start_response.json()
            conversation_id = start_data["conversation_id"]
            print(f"Conversation ID: {conversation_id}")
            
            # Test message
            print("\n2. Testing message...")
            message_response = requests.post(f"{base_url}/message", json={
                "conversation_id": conversation_id,
                "text": "My name is John Smith"
            })
            
            print(f"Message Status: {message_response.status_code}")
            print(f"Message Response: {message_response.text}")
            
            if message_response.status_code == 200:
                message_data = message_response.json()
                print(f"Success! AI Response: {message_data.get('assistant_message', 'No message')[:100]}...")
                print(f"Collected Info: {message_data.get('collected_info', {})}")
            else:
                print(f"Error: {message_response.text}")
        else:
            print(f"Start Error: {start_response.text}")
            
    except Exception as e:
        print(f"Exception: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    debug_simple_app()
