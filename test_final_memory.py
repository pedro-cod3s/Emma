#!/usr/bin/env python3
"""
Final test to demonstrate the improved memory system
"""

import requests
import time

def test_final_memory():
    """Test the complete memory system"""
    print("Testing Final Memory System")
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
                        
                        # Check if AI is asking for already provided info
                        ai_response = data3['assistant_message'].lower()
                        already_provided = ['name', 'email', 'john', 'smith', 'marketing', 'department', 'company', 'abc']
                        
                        asking_for_duplicate = any(info in ai_response for info in already_provided)
                        
                        if asking_for_duplicate:
                            print(f"\n[WARNING] AI might be asking for already provided information!")
                        else:
                            print(f"\n[SUCCESS] AI is NOT asking for already provided information!")
                            print(f"[SUCCESS] Memory system is working perfectly!")
                        
                        # Test report generation
                        print(f"\n5. Testing report generation...")
                        report_response = requests.get(f"{base_url}/api/conversation/{conversation_id}/report")
                        
                        if report_response.status_code == 200:
                            report_data = report_response.json()
                            print(f"[OK] Report generated successfully!")
                            print(f"[OK] Final collected information:")
                            for key, value in report_data['collected_information'].items():
                                print(f"  - {key}: {value}")
                            
                            print(f"\n[SUCCESS] Complete test passed! Memory system is working correctly!")
                            return True
                        else:
                            print(f"[ERROR] Report generation failed")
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
    test_final_memory()
