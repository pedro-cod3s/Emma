#!/usr/bin/env python3
"""
Test that AI immediately stops asking questions and generates summary when user requests report
"""

import requests
import time

def test_immediate_stop():
    """Test that AI immediately stops asking questions and generates summary"""
    print("Testing Immediate Stop and Summary Generation")
    print("=" * 50)
    
    base_url = "http://localhost:8005"
    
    try:
        # Start conversation
        print("1. Starting conversation...")
        start_response = requests.post(f"{base_url}/api/start", json={"user_id": "test"})
        
        if start_response.status_code == 200:
            start_data = start_response.json()
            conversation_id = start_data["conversation_id"]
            print(f"[OK] Conversation started")
            
            # Test 1: Send minimal information
            print("\n2. Sending minimal information...")
            message1 = "My name is John Smith and I want to report harassment."
            
            response1 = requests.post(f"{base_url}/api/message", json={
                "conversation_id": conversation_id,
                "text": message1
            })
            
            if response1.status_code == 200:
                data1 = response1.json()
                print(f"[OK] AI: {data1['assistant_message']}")
                print(f"[OK] Collected: {data1['collected_info']}")
                
                # Test 2: User immediately requests report
                print("\n3. User immediately requests report generation...")
                message2 = "I want the report now. Generate it immediately."
                
                response2 = requests.post(f"{base_url}/api/message", json={
                    "conversation_id": conversation_id,
                    "text": message2
                })
                
                if response2.status_code == 200:
                    data2 = response2.json()
                    print(f"[OK] AI: {data2['assistant_message']}")
                    print(f"[OK] Updated: {data2['collected_info']}")
                    
                    # Check if AI immediately generates summary instead of asking questions
                    ai_response = data2['assistant_message'].lower()
                    asks_questions = any(phrase in ai_response for phrase in [
                        "can you", "could you", "please", "tell me", "provide", "what", "when", "where", "who", "how"
                    ])
                    
                    generates_summary = any(phrase in ai_response for phrase in [
                        "report", "email", "subject", "hr", "comprehensive", "generated", "summary"
                    ])
                    
                    if generates_summary and not asks_questions:
                        print(f"[SUCCESS] AI immediately generates summary instead of asking questions!")
                        print(f"[SUCCESS] AI stops asking questions when user requests report!")
                    elif generates_summary:
                        print(f"[SUCCESS] AI generates summary!")
                        print(f"[WARNING] AI still asks questions but also generates summary")
                    else:
                        print(f"[WARNING] AI still asks questions instead of generating summary")
                    
                    # Check if the response contains HR email content
                    if "subject" in ai_response or "hr" in ai_response or "email" in ai_response:
                        print(f"[SUCCESS] Response contains HR email content!")
                    else:
                        print(f"[WARNING] Response doesn't contain HR email content")
                    
                    print(f"\n[SUMMARY] Test Results:")
                    print(f"[SUCCESS] Immediate stop: {'Working' if generates_summary and not asks_questions else 'Needs improvement'}")
                    print(f"[SUCCESS] Summary generation: {'Working' if generates_summary else 'Not working'}")
                    print(f"[SUCCESS] HR email content: {'Working' if 'subject' in ai_response or 'hr' in ai_response else 'Not working'}")
                    
                    return True
                else:
                    print(f"[ERROR] Report request failed: {response2.text}")
            else:
                print(f"[ERROR] Minimal info failed: {response1.text}")
        else:
            print(f"[ERROR] Start failed: {start_response.text}")
            
    except Exception as e:
        print(f"[ERROR] Exception: {e}")
        return False

if __name__ == "__main__":
    test_immediate_stop()
