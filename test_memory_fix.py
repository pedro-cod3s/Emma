#!/usr/bin/env python3
"""
Test the memory fix for the web app
"""

import requests
import time

def test_memory_fix():
    """Test that the AI doesn't ask for already provided information"""
    print("Testing Memory Fix")
    print("=" * 30)
    
    base_url = "http://localhost:8005"
    
    try:
        # Start conversation
        print("1. Starting conversation...")
        start_response = requests.post(f"{base_url}/api/start", json={"user_id": "test"})
        
        if start_response.status_code == 200:
            start_data = start_response.json()
            conversation_id = start_data["conversation_id"]
            print(f"[OK] Conversation started: {conversation_id}")
            
            # Send comprehensive message with multiple pieces of info
            print("\n2. Sending comprehensive message...")
            comprehensive_message = "My name is John Smith, I work in Marketing at ABC Company, my email is john@abc.com, and last Tuesday my supervisor Sarah made inappropriate comments about my appearance in the conference room."
            
            message_response = requests.post(f"{base_url}/api/message", json={
                "conversation_id": conversation_id,
                "text": comprehensive_message
            })
            
            if message_response.status_code == 200:
                message_data = message_response.json()
                print(f"[OK] AI Response: {message_data['assistant_message']}")
                print(f"[OK] Collected Info: {message_data['collected_info']}")
                
                # Send follow-up message
                print("\n3. Sending follow-up message...")
                follow_up_message = "It was sexual harassment - she made comments about my body and clothes in front of other colleagues."
                
                follow_up_response = requests.post(f"{base_url}/api/message", json={
                    "conversation_id": conversation_id,
                    "text": follow_up_message
                })
                
                if follow_up_response.status_code == 200:
                    follow_up_data = follow_up_response.json()
                    print(f"[OK] AI Response: {follow_up_data['assistant_message']}")
                    print(f"[OK] Updated Info: {follow_up_data['collected_info']}")
                    
                    # Check if AI is asking for already provided information
                    ai_response = follow_up_data['assistant_message'].lower()
                    already_provided = ['name', 'email', 'department', 'company', 'john', 'smith', 'abc', 'marketing']
                    
                    asking_for_duplicate = any(info in ai_response for info in already_provided)
                    
                    if asking_for_duplicate:
                        print(f"\n[WARNING] AI might be asking for already provided information!")
                        print(f"Response contains: {[info for info in already_provided if info in ai_response]}")
                    else:
                        print(f"\n[SUCCESS] AI is NOT asking for already provided information!")
                        print(f"[SUCCESS] Memory system is working correctly!")
                    
                    # Test report generation
                    print(f"\n4. Testing report generation...")
                    report_response = requests.get(f"{base_url}/api/conversation/{conversation_id}/report")
                    
                    if report_response.status_code == 200:
                        report_data = report_response.json()
                        print(f"[OK] Report generated successfully!")
                        print(f"[OK] Report contains: {list(report_data['collected_information'].keys())}")
                        
                        return True
                    else:
                        print(f"[ERROR] Report generation failed")
                else:
                    print(f"[ERROR] Follow-up message failed: {follow_up_response.text}")
            else:
                print(f"[ERROR] Message failed: {message_response.text}")
        else:
            print(f"[ERROR] Start failed: {start_response.text}")
            
    except Exception as e:
        print(f"[ERROR] Exception: {e}")
        return False

if __name__ == "__main__":
    test_memory_fix()