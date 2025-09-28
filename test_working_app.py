#!/usr/bin/env python3
"""
Test the working simple app
"""

import requests
import time
import json

def test_working_app():
    """Test the working simple app"""
    print("Testing Working Simple App")
    print("=" * 40)
    
    # Try different ports
    ports = [8000, 8001, 8002, 8003]
    base_url = None
    
    for port in ports:
        try:
            url = f"http://localhost:{port}"
            response = requests.get(f"{url}/", timeout=2)
            if response.status_code == 200:
                base_url = url
                print(f"Found working server on port {port}")
                break
        except:
            continue
    
    if not base_url:
        print("No working server found. Let's start one...")
        return False
    
    try:
        # Test start conversation
        print(f"\n1. Testing start conversation on {base_url}...")
        start_response = requests.post(f"{base_url}/start", json={
            "user_id": "test_working",
            "language": "en"
        })
        
        print(f"Status: {start_response.status_code}")
        if start_response.status_code == 200:
            start_data = start_response.json()
            conversation_id = start_data["conversation_id"]
            print(f"SUCCESS: Conversation started - {conversation_id}")
            print(f"AI Response: {start_data.get('assistant_message', 'No message')[:100]}...")
            
            # Test message
            print(f"\n2. Testing message...")
            message_response = requests.post(f"{base_url}/message", json={
                "conversation_id": conversation_id,
                "text": "My name is John Smith, I work in Marketing at ABC Company, my email is john@abc.com, and last Tuesday my supervisor Sarah made inappropriate comments about my appearance in the conference room."
            })
            
            print(f"Status: {message_response.status_code}")
            if message_response.status_code == 200:
                message_data = message_response.json()
                print(f"SUCCESS: Message processed")
                print(f"AI Response: {message_data.get('assistant_message', 'No message')[:100]}...")
                
                # Check collected info
                collected_info = message_data.get('collected_info', {})
                print(f"\nCollected Information:")
                for key, value in collected_info.items():
                    if value and value != "null":
                        print(f"  - {key}: {value}")
                
                # Test follow-up message
                print(f"\n3. Testing follow-up message...")
                follow_up_response = requests.post(f"{base_url}/message", json={
                    "conversation_id": conversation_id,
                    "text": "It was sexual harassment - she made comments about my body and clothes in front of other colleagues."
                })
                
                if follow_up_response.status_code == 200:
                    follow_up_data = follow_up_response.json()
                    print(f"SUCCESS: Follow-up processed")
                    print(f"AI Response: {follow_up_data.get('assistant_message', 'No message')[:100]}...")
                    
                    # Check if info was preserved
                    new_collected_info = follow_up_data.get('collected_info', {})
                    print(f"\nUpdated Collected Information:")
                    for key, value in new_collected_info.items():
                        if value and value != "null":
                            print(f"  - {key}: {value}")
                    
                    # Test report
                    print(f"\n4. Testing report generation...")
                    report_response = requests.get(f"{base_url}/conversation/{conversation_id}/report")
                    
                    if report_response.status_code == 200:
                        report_data = report_response.json()
                        print(f"SUCCESS: Report generated")
                        print(f"Report ID: {report_data.get('report_id', 'No ID')}")
                        print(f"Total fields collected: {len(report_data.get('answers', {}))}")
                        
                        print(f"\n🎉 SUCCESS: Simple app is working perfectly!")
                        return True
                    else:
                        print(f"Report Error: {report_response.text}")
                else:
                    print(f"Follow-up Error: {follow_up_response.text}")
            else:
                print(f"Message Error: {message_response.text}")
        else:
            print(f"Start Error: {start_response.text}")
            
    except Exception as e:
        print(f"Exception: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    test_working_app()
