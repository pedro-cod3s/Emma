#!/usr/bin/env python3
"""
Test with debug logging to see what's happening with the loop
"""

import requests
import time

def test_debug_loop():
    """Test with debug logging to identify the loop issue"""
    print("Testing Debug Loop Issue")
    print("=" * 30)
    
    base_url = "http://localhost:8005"
    
    try:
        # Start conversation
        print("1. Starting conversation...")
        start_response = requests.post(f"{base_url}/api/start", json={"user_id": "test"})
        
        if start_response.status_code == 200:
            start_data = start_response.json()
            conversation_id = start_data["conversation_id"]
            print(f"[OK] Conversation started")
            
            # Test 1: Send comprehensive information
            print("\n2. Sending comprehensive information...")
            message1 = "My name is John Smith, email john@abc.com, and last Tuesday my supervisor Sarah made inappropriate comments about my appearance in the conference room. It was sexual harassment and other colleagues witnessed it."
            
            response1 = requests.post(f"{base_url}/api/message", json={
                "conversation_id": conversation_id,
                "text": message1
            })
            
            if response1.status_code == 200:
                data1 = response1.json()
                print(f"[OK] AI: {data1['assistant_message']}")
                print(f"[OK] Collected: {data1['collected_info']}")
                
                # Test 2: Send another message to see if it loops
                print("\n3. Sending follow-up message...")
                message2 = "I want to generate the report now."
                
                response2 = requests.post(f"{base_url}/api/message", json={
                    "conversation_id": conversation_id,
                    "text": message2
                })
                
                if response2.status_code == 200:
                    data2 = response2.json()
                    print(f"[OK] AI: {data2['assistant_message']}")
                    print(f"[OK] Updated: {data2['collected_info']}")
                    
                    # Test 3: Send another message to see if it still loops
                    print("\n4. Sending another message...")
                    message3 = "Please create the report."
                    
                    response3 = requests.post(f"{base_url}/api/message", json={
                        "conversation_id": conversation_id,
                        "text": message3
                    })
                    
                    if response3.status_code == 200:
                        data3 = response3.json()
                        print(f"[OK] AI: {data3['assistant_message']}")
                        print(f"[OK] Final: {data3['collected_info']}")
                        
                        # Check if AI is still asking for incident details
                        ai_response = data3['assistant_message'].lower()
                        asking_for_incident = any(phrase in ai_response for phrase in [
                            "what happened", "describe", "details", "incident", "specifically"
                        ])
                        
                        if asking_for_incident:
                            print(f"[WARNING] AI is still asking for incident details!")
                            print(f"[WARNING] This indicates the loop issue is still present")
                        else:
                            print(f"[SUCCESS] AI is not asking for incident details!")
                            print(f"[SUCCESS] Loop issue appears to be fixed!")
                        
                        return True
                    else:
                        print(f"[ERROR] Third message failed: {response3.text}")
                else:
                    print(f"[ERROR] Second message failed: {response2.text}")
            else:
                print(f"[ERROR] First message failed: {response1.text}")
        else:
            print(f"[ERROR] Start failed: {start_response.text}")
            
    except Exception as e:
        print(f"[ERROR] Exception: {e}")
        return False

if __name__ == "__main__":
    test_debug_loop()
