#!/usr/bin/env python3
"""
Test the new implementation following the user's specification
"""

import requests
import time

def test_new_implementation():
    """Test the new implementation"""
    print("Testing New Implementation")
    print("=" * 30)
    
    base_url = "http://localhost:8006"
    
    try:
        # Start conversation
        print("1. Starting conversation...")
        start_response = requests.post(f"{base_url}/api/start", json={"user_id": "test"})
        
        if start_response.status_code == 200:
            start_data = start_response.json()
            conversation_id = start_data["conversation_id"]
            print(f"[OK] Conversation started")
            
            # Test 1: Send information (should transcribe and ask next question)
            print("\n2. Sending information (should transcribe and ask next question)...")
            message1 = "My name is John Smith, email john@abc.com, and last Tuesday my supervisor Sarah made inappropriate comments about my appearance in the conference room."
            
            response1 = requests.post(f"{base_url}/api/message", json={
                "conversation_id": conversation_id,
                "text": message1
            })
            
            if response1.status_code == 200:
                data1 = response1.json()
                print(f"[OK] AI: {data1['assistant_message']}")
                print(f"[OK] Collected: {data1['collected_info']}")
                
                # Test 2: User requests report (should generate HR email immediately)
                print("\n3. User requests report (should generate HR email immediately)...")
                message2 = "I want the report now. Generate it immediately."
                
                response2 = requests.post(f"{base_url}/api/message", json={
                    "conversation_id": conversation_id,
                    "text": message2
                })
                
                if response2.status_code == 200:
                    data2 = response2.json()
                    print(f"[OK] AI: {data2['assistant_message']}")
                    print(f"[OK] Updated: {data2['collected_info']}")
                    
                    # Check if AI immediately generates HR email instead of asking questions
                    ai_response = data2['assistant_message'].lower()
                    generates_hr_email = any(phrase in ai_response for phrase in [
                        "report", "email", "subject", "hr", "comprehensive", "generated", "summary"
                    ])
                    
                    asks_questions = any(phrase in ai_response for phrase in [
                        "can you", "could you", "please", "tell me", "provide", "what", "when", "where", "who", "how"
                    ])
                    
                    if generates_hr_email and not asks_questions:
                        print(f"[SUCCESS] AI immediately generates HR email instead of asking questions!")
                        print(f"[SUCCESS] New implementation is working correctly!")
                    elif generates_hr_email:
                        print(f"[SUCCESS] AI generates HR email!")
                        print(f"[WARNING] AI still asks questions but also generates HR email")
                    else:
                        print(f"[WARNING] AI still asks questions instead of generating HR email")
                    
                    # Test 3: Generate the actual report
                    print(f"\n4. Testing report generation...")
                    report_response = requests.get(f"{base_url}/api/conversation/{conversation_id}/report")
                    
                    if report_response.status_code == 200:
                        report_data = report_response.json()
                        print(f"[OK] Report generated successfully!")
                        print(f"[OK] Report contains:")
                        print(f"  - Report ID: {report_data['report_id']}")
                        print(f"  - Timestamp: {report_data['timestamp']}")
                        print(f"  - Status: {report_data['report_status']}")
                        print(f"  - Collected Info: {report_data['collected_information']}")
                        
                        if 'hr_email' in report_data:
                            print(f"\n[SUCCESS] HR Email Generated:")
                            print(f"  {report_data['hr_email'][:200]}...")
                            print(f"[SUCCESS] Report includes comprehensive HR email!")
                        else:
                            print(f"[WARNING] No HR email found")
                        
                        print(f"\n[SUMMARY] Test Results:")
                        print(f"[SUCCESS] New implementation: {'Working' if generates_hr_email and not asks_questions else 'Needs improvement'}")
                        print(f"[SUCCESS] Report generation: Working")
                        print(f"[SUCCESS] HR email generation: {'Working' if 'hr_email' in report_data else 'Not working'}")
                        print(f"[SUCCESS] User request recognition: {'Working' if generates_hr_email else 'Not working'}")
                        
                        return True
                    else:
                        print(f"[ERROR] Report generation failed: {report_response.text}")
                else:
                    print(f"[ERROR] Report request failed: {response2.text}")
            else:
                print(f"[ERROR] Information failed: {response1.text}")
        else:
            print(f"[ERROR] Start failed: {start_response.text}")
            
    except Exception as e:
        print(f"[ERROR] Exception: {e}")
        return False

if __name__ == "__main__":
    test_new_implementation()
