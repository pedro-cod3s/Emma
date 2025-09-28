#!/usr/bin/env python3
"""
Test the simple system performance
"""

import requests
import time
import json

def test_simple_system():
    """Test the simple system performance"""
    print("Testing Simple AI Harassment Reporting System")
    print("=" * 50)
    
    base_url = "http://localhost:8000"
    
    try:
        # Start conversation
        print("1. Starting conversation...")
        start_time = time.time()
        start_response = requests.post(f"{base_url}/start", json={
            "user_id": "test_user",
            "language": "en"
        })
        start_duration = time.time() - start_time
        
        if start_response.status_code != 200:
            print(f"ERROR: Failed to start conversation: {start_response.text}")
            return False
            
        conversation_data = start_response.json()
        conversation_id = conversation_data["conversation_id"]
        print(f"SUCCESS: Conversation started in {start_duration:.2f}s")
        print(f"AI Response: {conversation_data['assistant_message'][:100]}...")
        
        # Test comprehensive message
        print("\n2. Testing comprehensive message...")
        comprehensive_message = "My name is John Smith, I work in Marketing at ABC Company, my email is john@abc.com, and last Tuesday my supervisor Sarah Johnson made inappropriate comments about my appearance in the conference room. This was clearly sexual harassment and I'm feeling very anxious about this situation."
        
        message_time = time.time()
        message_response = requests.post(f"{base_url}/message", json={
            "conversation_id": conversation_id,
            "text": comprehensive_message
        })
        message_duration = time.time() - message_time
        
        if message_response.status_code != 200:
            print(f"ERROR: Failed to send message: {message_response.text}")
            return False
            
        response_data = message_response.json()
        print(f"SUCCESS: Message processed in {message_duration:.2f}s")
        print(f"AI Response: {response_data['assistant_message'][:100]}...")
        
        # Check progress
        progress = response_data.get("progress", {})
        print(f"Progress: {progress.get('completed', 0)}/{progress.get('total_fields', 0)} fields completed")
        
        # Check collected information
        collected_info = response_data.get("collected_info", {})
        print(f"Collected Information:")
        for key, value in collected_info.items():
            if value and value != "null":
                print(f"  - {key}: {value}")
        
        # Test follow-up message
        print("\n3. Testing follow-up message...")
        follow_up_message = "Yes, there were two witnesses: Lisa Chen and Mike Rodriguez who saw everything happen."
        
        follow_up_time = time.time()
        follow_up_response = requests.post(f"{base_url}/message", json={
            "conversation_id": conversation_id,
            "text": follow_up_message
        })
        follow_up_duration = time.time() - follow_up_time
        
        if follow_up_response.status_code != 200:
            print(f"ERROR: Failed to send follow-up: {follow_up_response.text}")
            return False
            
        follow_up_data = follow_up_response.json()
        print(f"SUCCESS: Follow-up processed in {follow_up_duration:.2f}s")
        print(f"AI Response: {follow_up_data['assistant_message'][:100]}...")
        
        # Final progress
        final_progress = follow_up_data.get("progress", {})
        print(f"Final Progress: {final_progress.get('completed', 0)}/{final_progress.get('total_fields', 0)} fields completed")
        
        # Test report generation
        print("\n4. Testing report generation...")
        report_time = time.time()
        report_response = requests.get(f"{base_url}/conversation/{conversation_id}/report")
        report_duration = time.time() - report_time
        
        if report_response.status_code == 200:
            report_data = report_response.json()
            print(f"SUCCESS: Report generated in {report_duration:.2f}s")
            print(f"Report ID: {report_data.get('report_id', 'N/A')}")
            print(f"Collected Information: {len(report_data.get('collected_information', {}))} fields")
        else:
            print(f"ERROR: Failed to generate report: {report_response.text}")
        
        print("\n" + "=" * 50)
        print("PERFORMANCE SUMMARY:")
        print(f"- Start conversation: {start_duration:.2f}s")
        print(f"- Process comprehensive message: {message_duration:.2f}s")
        print(f"- Process follow-up message: {follow_up_duration:.2f}s")
        print(f"- Generate report: {report_duration:.2f}s")
        print(f"- Total time: {start_duration + message_duration + follow_up_duration + report_duration:.2f}s")
        print("\nSUCCESS: Simple system is working efficiently!")
        return True
        
    except Exception as e:
        print(f"ERROR: Test failed with error: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    test_simple_system()
