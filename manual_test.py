#!/usr/bin/env python3
"""
Manual test for simple app - step by step
"""

import requests
import json

def manual_test():
    """Manual test step by step"""
    print("Manual Test for Simple App")
    print("=" * 30)
    
    base_url = "http://localhost:8000"
    
    try:
        # Step 1: Start conversation
        print("Step 1: Starting conversation...")
        start_response = requests.post(f"{base_url}/start", json={
            "user_id": "manual_test",
            "language": "en"
        })
        
        if start_response.status_code == 200:
            start_data = start_response.json()
            conversation_id = start_data["conversation_id"]
            print(f"✅ SUCCESS: Conversation started")
            print(f"Conversation ID: {conversation_id}")
            print(f"AI Response: {start_data['assistant_message'][:100]}...")
            
            # Step 2: Send comprehensive message
            print(f"\nStep 2: Sending comprehensive message...")
            message_response = requests.post(f"{base_url}/message", json={
                "conversation_id": conversation_id,
                "text": "My name is John Smith, I work in Marketing at ABC Company, my email is john@abc.com, and last Tuesday my supervisor Sarah made inappropriate comments about my appearance in the conference room."
            })
            
            if message_response.status_code == 200:
                message_data = message_response.json()
                print(f"✅ SUCCESS: Message processed")
                print(f"AI Response: {message_data['assistant_message'][:100]}...")
                
                # Show collected info
                collected_info = message_data.get('collected_info', {})
                print(f"\nCollected Information:")
                for key, value in collected_info.items():
                    if value and value != "null":
                        print(f"  - {key}: {value}")
                
                # Step 3: Send follow-up message
                print(f"\nStep 3: Sending follow-up message...")
                follow_up_response = requests.post(f"{base_url}/message", json={
                    "conversation_id": conversation_id,
                    "text": "It was sexual harassment - she made comments about my body and clothes in front of other colleagues."
                })
                
                if follow_up_response.status_code == 200:
                    follow_up_data = follow_up_response.json()
                    print(f"✅ SUCCESS: Follow-up processed")
                    print(f"AI Response: {follow_up_data['assistant_message'][:100]}...")
                    
                    # Show updated collected info
                    updated_info = follow_up_data.get('collected_info', {})
                    print(f"\nUpdated Collected Information:")
                    for key, value in updated_info.items():
                        if value and value != "null":
                            print(f"  - {key}: {value}")
                    
                    # Step 4: Generate report
                    print(f"\nStep 4: Generating report...")
                    report_response = requests.get(f"{base_url}/conversation/{conversation_id}/report")
                    
                    if report_response.status_code == 200:
                        report_data = report_response.json()
                        print(f"✅ SUCCESS: Report generated")
                        print(f"Report ID: {report_data.get('report_id', 'No ID')}")
                        print(f"Total fields: {len(report_data.get('answers', {}))}")
                        
                        print(f"\n🎉 ALL TESTS PASSED! The simple app is working perfectly!")
                        return True
                    else:
                        print(f"❌ Report Error: {report_response.text}")
                else:
                    print(f"❌ Follow-up Error: {follow_up_response.text}")
            else:
                print(f"❌ Message Error: {message_response.text}")
        else:
            print(f"❌ Start Error: {start_response.text}")
            
    except Exception as e:
        print(f"❌ Exception: {e}")
        return False

if __name__ == "__main__":
    manual_test()
