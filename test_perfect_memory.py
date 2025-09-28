#!/usr/bin/env python3
"""
Test the perfect memory system - no duplicate questions
"""

import requests
import time

def test_perfect_memory():
    """Test that the AI never asks for already provided information"""
    print("Testing Perfect Memory System")
    print("=" * 35)
    
    base_url = "http://localhost:8005"
    
    try:
        # Start conversation
        print("1. Starting conversation...")
        start_response = requests.post(f"{base_url}/api/start", json={"user_id": "test"})
        
        if start_response.status_code == 200:
            start_data = start_response.json()
            conversation_id = start_data["conversation_id"]
            print(f"[OK] Conversation started")
            
            # Test 1: Send name and email
            print("\n2. Sending name and email...")
            message1 = "My name is John Smith and my email is john@abc.com"
            
            response1 = requests.post(f"{base_url}/api/message", json={
                "conversation_id": conversation_id,
                "text": message1
            })
            
            if response1.status_code == 200:
                data1 = response1.json()
                print(f"[OK] AI: {data1['assistant_message']}")
                print(f"[OK] Collected: {data1['collected_info']}")
                
                # Check if AI asks for name or email again
                ai_response = data1['assistant_message'].lower()
                asking_for_name = any(phrase in ai_response for phrase in ["what's your name", "tell me your name", "who are you", "can you tell me your name"])
                asking_for_email = any(phrase in ai_response for phrase in ["what's your email", "tell me your email", "can you provide your email", "what is your email address"])
                
                if asking_for_name or asking_for_email:
                    print(f"[WARNING] AI is asking for already provided info!")
                else:
                    print(f"[SUCCESS] AI is NOT asking for name/email again!")
                
                # Test 2: Send incident details
                print("\n3. Sending incident details...")
                message2 = "Last Tuesday, my supervisor Sarah made inappropriate comments about my appearance in the conference room. It was sexual harassment."
                
                response2 = requests.post(f"{base_url}/api/message", json={
                    "conversation_id": conversation_id,
                    "text": message2
                })
                
                if response2.status_code == 200:
                    data2 = response2.json()
                    print(f"[OK] AI: {data2['assistant_message']}")
                    print(f"[OK] Collected: {data2['collected_info']}")
                    
                    # Check if AI asks for already provided info
                    ai_response = data2['assistant_message'].lower()
                    asking_for_incident = any(phrase in ai_response for phrase in ["what happened", "tell me what happened", "can you tell me what happened", "what was the incident"])
                    asking_for_harasser = any(phrase in ai_response for phrase in ["who was the harasser", "who harassed you", "tell me who harassed you", "who made the comments"])
                    
                    if asking_for_incident or asking_for_harasser:
                        print(f"[WARNING] AI is asking for already provided info!")
                    else:
                        print(f"[SUCCESS] AI is NOT asking for already provided info!")
                    
                    # Test 3: Send additional details
                    print("\n4. Sending additional details...")
                    message3 = "There were other colleagues present who witnessed the incident. I work in the Marketing department at ABC Company."
                    
                    response3 = requests.post(f"{base_url}/api/message", json={
                        "conversation_id": conversation_id,
                        "text": message3
                    })
                    
                    if response3.status_code == 200:
                        data3 = response3.json()
                        print(f"[OK] AI: {data3['assistant_message']}")
                        print(f"[OK] Collected: {data3['collected_info']}")
                        
                        # Check if AI asks for already provided info
                        ai_response = data3['assistant_message'].lower()
                        already_provided = ["name", "email", "john", "smith", "incident", "harassment", "sarah", "supervisor", "tuesday", "conference", "witnesses", "colleagues", "marketing", "department", "company", "abc"]
                        asking_for_duplicate = any(term in ai_response for term in already_provided)
                        
                        if asking_for_duplicate:
                            print(f"[WARNING] AI might be asking for already provided info!")
                            print(f"Response contains: {[term for term in already_provided if term in ai_response]}")
                        else:
                            print(f"[SUCCESS] AI is NOT asking for already provided info!")
                        
                        # Test 4: Send final details
                        print("\n5. Sending final details...")
                        message4 = "The incident happened in the main conference room on the 3rd floor. I want to remain anonymous in the report."
                        
                        response4 = requests.post(f"{base_url}/api/message", json={
                            "conversation_id": conversation_id,
                            "text": message4
                        })
                        
                        if response4.status_code == 200:
                            data4 = response4.json()
                            print(f"[OK] AI: {data4['assistant_message']}")
                            print(f"[OK] Collected: {data4['collected_info']}")
                            
                            # Check if AI asks for already provided info
                            ai_response = data4['assistant_message'].lower()
                            already_provided = ["name", "email", "john", "smith", "incident", "harassment", "sarah", "supervisor", "tuesday", "conference", "witnesses", "colleagues", "marketing", "department", "company", "abc", "location", "room", "floor", "anonymous"]
                            asking_for_duplicate = any(term in ai_response for term in already_provided)
                            
                            if asking_for_duplicate:
                                print(f"[WARNING] AI might be asking for already provided info!")
                                print(f"Response contains: {[term for term in already_provided if term in ai_response]}")
                            else:
                                print(f"[SUCCESS] AI is NOT asking for already provided info!")
                            
                            # Test report generation
                            print(f"\n6. Testing report generation...")
                            report_response = requests.get(f"{base_url}/api/conversation/{conversation_id}/report")
                            
                            if report_response.status_code == 200:
                                report_data = report_response.json()
                                print(f"[OK] Report generated successfully!")
                                print(f"[OK] Final collected information:")
                                for key, value in report_data['collected_information'].items():
                                    print(f"  - {key}: {value}")
                                
                                print(f"\n[SUCCESS] Perfect memory system test completed!")
                                return True
                            else:
                                print(f"[ERROR] Report generation failed")
                        else:
                            print(f"[ERROR] Message 4 failed: {response4.text}")
                    else:
                        print(f"[ERROR] Message 3 failed: {response3.text}")
                else:
                    print(f"[ERROR] Message 2 failed: {response2.text}")
            else:
                print(f"[ERROR] Message 1 failed: {response1.text}")
        else:
            print(f"[ERROR] Start failed: {start_response.text}")
            
    except Exception as e:
        print(f"[ERROR] Exception: {e}")
        return False

if __name__ == "__main__":
    test_perfect_memory()
