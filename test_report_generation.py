#!/usr/bin/env python3
"""
Test the improved report generation logic
"""

import requests
import time

def test_report_generation():
    """Test that the AI suggests report generation when it has enough info"""
    print("Testing Report Generation Logic")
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
            
            # Test 1: Send comprehensive message with all essential info
            print("\n2. Sending comprehensive message with essential info...")
            comprehensive_message = "My name is John Smith, email john@abc.com, and last Tuesday my supervisor Sarah made inappropriate comments about my appearance in the conference room. It was sexual harassment."
            
            response = requests.post(f"{base_url}/api/message", json={
                "conversation_id": conversation_id,
                "text": comprehensive_message
            })
            
            if response.status_code == 200:
                data = response.json()
                print(f"[OK] AI Response: {data['assistant_message']}")
                print(f"[OK] Collected Info: {data['collected_info']}")
                
                # Check if AI suggests report generation
                ai_response = data['assistant_message'].lower()
                suggests_report = any(phrase in ai_response for phrase in [
                    "report", "generate", "create", "final", "everything i need"
                ])
                
                if suggests_report:
                    print(f"[SUCCESS] AI is suggesting report generation!")
                else:
                    print(f"[WARNING] AI is NOT suggesting report generation yet")
                
                # Test 2: Send additional details
                print("\n3. Sending additional details...")
                additional_message = "There were other colleagues present who witnessed the incident. I work in the Marketing department."
                
                response2 = requests.post(f"{base_url}/api/message", json={
                    "conversation_id": conversation_id,
                    "text": additional_message
                })
                
                if response2.status_code == 200:
                    data2 = response2.json()
                    print(f"[OK] AI Response: {data2['assistant_message']}")
                    print(f"[OK] Updated Info: {data2['collected_info']}")
                    
                    # Check if AI suggests report generation
                    ai_response2 = data2['assistant_message'].lower()
                    suggests_report2 = any(phrase in ai_response2 for phrase in [
                        "report", "generate", "create", "final", "everything i need"
                    ])
                    
                    if suggests_report2:
                        print(f"[SUCCESS] AI is suggesting report generation!")
                    else:
                        print(f"[WARNING] AI is NOT suggesting report generation yet")
                    
                    # Test 3: Send one more message to see if it triggers
                    print("\n4. Sending final details...")
                    final_message = "I want to remain anonymous in the report."
                    
                    response3 = requests.post(f"{base_url}/api/message", json={
                        "conversation_id": conversation_id,
                        "text": final_message
                    })
                    
                    if response3.status_code == 200:
                        data3 = response3.json()
                        print(f"[OK] AI Response: {data3['assistant_message']}")
                        print(f"[OK] Final Info: {data3['collected_info']}")
                        
                        # Check if AI suggests report generation
                        ai_response3 = data3['assistant_message'].lower()
                        suggests_report3 = any(phrase in ai_response3 for phrase in [
                            "report", "generate", "create", "final", "everything i need"
                        ])
                        
                        if suggests_report3:
                            print(f"[SUCCESS] AI is suggesting report generation!")
                            print(f"[SUCCESS] Report generation logic is working!")
                        else:
                            print(f"[WARNING] AI is still NOT suggesting report generation")
                            print(f"[WARNING] This might indicate the logic needs further improvement")
                        
                        # Test report generation
                        print(f"\n5. Testing report generation...")
                        report_response = requests.get(f"{base_url}/api/conversation/{conversation_id}/report")
                        
                        if report_response.status_code == 200:
                            report_data = report_response.json()
                            print(f"[OK] Report generated successfully!")
                            print(f"[OK] Final collected information:")
                            for key, value in report_data['collected_information'].items():
                                print(f"  - {key}: {value}")
                            
                            return True
                        else:
                            print(f"[ERROR] Report generation failed")
                    else:
                        print(f"[ERROR] Final message failed: {response3.text}")
                else:
                    print(f"[ERROR] Additional message failed: {response2.text}")
            else:
                print(f"[ERROR] Comprehensive message failed: {response.text}")
        else:
            print(f"[ERROR] Start failed: {start_response.text}")
            
    except Exception as e:
        print(f"[ERROR] Exception: {e}")
        return False

if __name__ == "__main__":
    test_report_generation()
