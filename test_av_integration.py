#!/usr/bin/env python3
"""
Test script for Audio/Video integration with Beyond Presence
"""

import requests
import json
import time

def test_beyond_presence_auth():
    """Test Beyond Presence API authentication"""
    print("🔐 Testing Beyond Presence API authentication...")
    
    # You'll need to replace this with your actual API key
    api_key = "your_beyond_presence_api_key_here"
    
    try:
        response = requests.get(
            "https://api.bey.dev/latest/auth/verify",
            headers={
                "Content-Type": "application/json",
                "x-api-key": api_key
            }
        )
        
        print(f"Status Code: {response.status_code}")
        print(f"Response: {response.text}")
        
        if response.status_code == 200:
            print("✅ Authentication successful!")
            return True
        else:
            print("❌ Authentication failed!")
            return False
            
    except Exception as e:
        print(f"❌ Error testing authentication: {e}")
        return False

def test_avatar_list():
    """Test getting available avatars"""
    print("\n🤖 Testing avatar list...")
    
    api_key = "your_beyond_presence_api_key_here"
    
    try:
        response = requests.get(
            "https://api.bey.dev/latest/avatar",
            headers={
                "Content-Type": "application/json",
                "x-api-key": api_key
            }
        )
        
        print(f"Status Code: {response.status_code}")
        print(f"Response: {response.text}")
        
        if response.status_code == 200:
            print("✅ Avatar list retrieved successfully!")
            return True
        else:
            print("❌ Failed to get avatar list!")
            return False
            
    except Exception as e:
        print(f"❌ Error getting avatars: {e}")
        return False

def test_audio_video_app():
    """Test the audio/video enhanced app"""
    print("\n🎤📹 Testing Audio/Video Enhanced App...")
    
    base_url = "http://localhost:8008"
    
    try:
        # Test starting conversation
        print("Starting conversation...")
        start_response = requests.post(f"{base_url}/api/start", json={"user_id": "test_av"})
        
        if start_response.status_code == 200:
            data = start_response.json()
            print(f"✅ Conversation started: {data['conversation_id']}")
            print(f"Audio URL: {data.get('audio_url', 'None')}")
            print(f"Video URL: {data.get('video_url', 'None')}")
            print(f"Error: {data.get('error', 'None')}")
            
            # Test sending a message
            print("\nSending test message...")
            message_response = requests.post(f"{base_url}/api/message", json={
                "conversation_id": data['conversation_id'],
                "text": "My name is John Smith and I want to report harassment"
            })
            
            if message_response.status_code == 200:
                msg_data = message_response.json()
                print(f"✅ Message processed successfully!")
                print(f"Audio URL: {msg_data.get('audio_url', 'None')}")
                print(f"Video URL: {msg_data.get('video_url', 'None')}")
                print(f"Error: {msg_data.get('error', 'None')}")
            else:
                print(f"❌ Message failed: {message_response.status_code}")
        else:
            print(f"❌ Failed to start conversation: {start_response.status_code}")
            
    except Exception as e:
        print(f"❌ Error testing app: {e}")

if __name__ == "__main__":
    print("🚀 Testing Beyond Presence Integration")
    print("=" * 50)
    
    # Test 1: Authentication
    auth_success = test_beyond_presence_auth()
    
    # Test 2: Avatar list
    avatar_success = test_avatar_list()
    
    # Test 3: Audio/Video app (if running)
    print("\n" + "=" * 50)
    test_audio_video_app()
    
    print("\n" + "=" * 50)
    print("🏁 Testing complete!")
    
    if not auth_success:
        print("\n⚠️  IMPORTANT: Please update your Beyond Presence API key in key.env")
        print("   Replace 'your_beyond_presence_api_key_here' with your actual API key")
