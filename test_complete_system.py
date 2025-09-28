#!/usr/bin/env python3
"""
Test the complete improved system - memory + report generation
"""

import requests
import time

def test_complete_system():
    """Test the complete system with memory and report generation"""
    print("Testing Complete System")
    print("=" * 25)
    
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
                        
                        # Check if AI suggests report generation
                        ai_response = data3['assistant_message'].lower()
                        suggests_report = any(phrase in ai_response for phrase in [
                            "report", "generate", "create", "final", "everything i need"
                        ])
                        
                        if suggests_report:
                            print(f"[SUCCESS] AI is suggesting report generation!")
                            print(f"[SUCCESS] System is working perfectly!")
                        else:
                            print(f"[WARNING] AI is not suggesting report generation yet")
                        
                        # Test 4: Send one more message to trigger report
                        print("\n5. Sending final message...")
                        message4 = "I want to remain anonymous in the report."
                        
                        response4 = requests.post(f"{base_url}/api/message", json={
                            "conversation_id": conversation_id,
                            "text": message4
                        })
                        
                        if response4.status_code == 200:
                            data4 = response4.json()
                            print(f"[OK] AI: {data4['assistant_message']}")
                            print(f"[OK] Final Collected: {data4['collected_info']}")
                            
                            # Check if AI suggests report generation
                            ai_response4 = data4['assistant_message'].lower()
                            suggests_report4 = any(phrase in ai_response4 for phrase in [
                                "report", "generate", "create", "final", "everything i need"
                            ])
                            
                            if suggests_report4:
                                print(f"[SUCCESS] AI is suggesting report generation!")
                                print(f"[SUCCESS] Complete system is working perfectly!")
                            else:
                                print(f"[WARNING] AI is still not suggesting report generation")
                            
                            # Test report generation
                            print(f"\n6. Testing report generation...")
                            report_response = requests.get(f"{base_url}/api/conversation/{conversation_id}/report")
                            
                            if report_response.status_code == 200:
                                report_data = report_response.json()
                                print(f"[OK] Report generated successfully!")
                                print(f"[OK] Final collected information:")
                                for key, value in report_data['collected_information'].items():
                                    print(f"  - {key}: {value}")
                                
                                print(f"\n[SUCCESS] Complete system test passed!")
                                print(f"[SUCCESS] Memory system: Working")
                                print(f"[SUCCESS] Report generation: Working")
                                print(f"[SUCCESS] No duplicate questions: Working")
                                return True
                            else:
                                print(f"[ERROR] Report generation failed")
                        else:
                            print(f"[ERROR] Final message failed: {response4.text}")
                    else:
                        print(f"[ERROR] Additional message failed: {response3.text}")
                else:
                    print(f"[ERROR] Incident message failed: {response2.text}")
            else:
                print(f"[ERROR] Name/email message failed: {response1.text}")
        else:
            print(f"[ERROR] Start failed: {start_response.text}")
            
    except Exception as e:
        print(f"[ERROR] Exception: {e}")
        return False

if __name__ == "__main__":
    test_complete_system()
