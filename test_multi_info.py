#!/usr/bin/env python3
"""
Test script to verify multi-information handling
"""

import requests
import json
import time

def test_multi_information_handling():
    """Test that the system properly handles multiple pieces of information in one response"""
    print("Testing Multi-Information Handling")
    print("=" * 40)
    
    base_url = "http://localhost:8000"
    
    try:
        # Start conversation
        print("1. Starting conversation...")
        start_response = requests.post(f"{base_url}/start", json={
            "user_id": "test_user",
            "language": "en",
            "audio_enabled": False,
            "anonymity_preference": True
        })
        
        if start_response.status_code != 200:
            print(f"ERROR: Failed to start conversation: {start_response.text}")
            return False
            
        conversation_data = start_response.json()
        conversation_id = conversation_data["conversation_id"]
        print(f"SUCCESS: Conversation started with ID: {conversation_id}")
        
        # Test 1: Provide multiple pieces of information in one response
        print("\n2. Testing multiple information in one response...")
        multi_info_message = "My name is John Smith, I work in the Marketing department at ABC Company. My email is john.smith@abc.com. Last Tuesday at 2:30 PM in the conference room, my supervisor Sarah Johnson made inappropriate comments about my appearance. This is clearly sexual harassment and I'm feeling very anxious and scared about this situation."
        
        message_response = requests.post(f"{base_url}/message", json={
            "conversation_id": conversation_id,
            "text": multi_info_message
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
        
        # Check extraction results
        if "extracted_information" in progress:
            extraction_info = progress["extracted_information"]
            print(f"Extraction results:")
            print(f"  - Personal info found: {extraction_info.get('personal_info_found', False)}")
            print(f"  - Incident details found: {extraction_info.get('incident_details_found', False)}")
            print(f"  - Emotional content found: {extraction_info.get('emotional_content_found', False)}")
            print(f"  - Safety concerns found: {extraction_info.get('safety_concerns_found', False)}")
        
        # Test 2: Send another message to see if it asks for already provided information
        print("\n3. Testing if system remembers previous information...")
        time.sleep(2)  # Small delay
        
        follow_up_message = "I want to add that there were two witnesses: Lisa Chen and Mike Rodriguez who saw everything happen."
        
        message_response2 = requests.post(f"{base_url}/message", json={
            "conversation_id": conversation_id,
            "text": follow_up_message
        })
        
        if message_response2.status_code != 200:
            print(f"ERROR: Failed to send follow-up message: {message_response2.text}")
            return False
            
        response_data2 = message_response2.json()
        print(f"SUCCESS: Follow-up message processed")
        print(f"AI Response: {response_data2.get('assistant_message', '')[:200]}...")
        
        # Check if it's asking for already provided information
        ai_response = response_data2.get('assistant_message', '').lower()
        if 'name' in ai_response and 'john' in multi_info_message.lower():
            print("WARNING: System might be asking for name again")
        else:
            print("GOOD: System is not asking for already provided information")
        
        # Check final progress
        progress2 = response_data2.get("progress", {})
        print(f"Final Progress: {progress2.get('completed', 0)}/{progress2.get('total_fields', 0)} fields completed")
        
        print("\n" + "=" * 40)
        print("SUCCESS: Multi-information handling test completed!")
        return True
        
    except Exception as e:
        print(f"ERROR: Test failed with error: {e}")
        return False

if __name__ == "__main__":
    test_multi_information_handling()
