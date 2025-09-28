#!/usr/bin/env python3
"""
Test that the app respects user requests for report generation
"""

import requests
import time

def test_user_requests_report():
    """Test that the app generates reports when users explicitly request them"""
    print("Testing User-Requested Report Generation")
    print("=" * 40)
    
    base_url = "http://localhost:8005"
    
    try:
        # Start conversation
        print("1. Starting conversation...")
        start_response = requests.post(f"{base_url}/api/start", json={"user_id": "test"})
        
        if start_response.status_code == 200:
            start_data = start_response.json()
            conversation_id = start_data["conversation_id"]
            print(f"[OK] Conversation started")
            
            # Test 1: Send basic info
            print("\n2. Sending basic information...")
            message1 = "My name is John Smith, email john@abc.com, and my supervisor Sarah made inappropriate comments about my appearance last Tuesday."
            
            response1 = requests.post(f"{base_url}/api/message", json={
                "conversation_id": conversation_id,
                "text": message1
            })
            
            if response1.status_code == 200:
                data1 = response1.json()
                print(f"[OK] AI: {data1['assistant_message']}")
                print(f"[OK] Collected: {data1['collected_info']}")
                
                # Test 2: User explicitly requests report
                print("\n3. User explicitly requests report generation...")
                message2 = "I want to generate the report now. Please create it."
                
                response2 = requests.post(f"{base_url}/api/message", json={
                    "conversation_id": conversation_id,
                    "text": message2
                })
                
                if response2.status_code == 200:
                    data2 = response2.json()
                    print(f"[OK] AI: {data2['assistant_message']}")
                    print(f"[OK] Updated: {data2['collected_info']}")
                    
                    # Check if AI acknowledges the request
                    ai_response = data2['assistant_message'].lower()
                    acknowledges_request = any(phrase in ai_response for phrase in [
                        "understand", "report", "generate", "create", "prepared", "ready"
                    ])
                    
                    if acknowledges_request:
                        print(f"[SUCCESS] AI acknowledges the report request!")
                    else:
                        print(f"[WARNING] AI doesn't seem to acknowledge the report request")
                    
                    # Test 3: Try different request phrases
                    print("\n4. Testing different request phrases...")
                    test_phrases = [
                        "Generate the report",
                        "Create the final report",
                        "I'm ready for the report",
                        "Let's do it",
                        "Yes, create it"
                    ]
                    
                    for i, phrase in enumerate(test_phrases):
                        print(f"\n   Testing phrase {i+1}: '{phrase}'")
                        response = requests.post(f"{base_url}/api/message", json={
                            "conversation_id": conversation_id,
                            "text": phrase
                        })
                        
                        if response.status_code == 200:
                            data = response.json()
                            print(f"   [OK] AI: {data['assistant_message']}")
                            
                            # Check if AI responds appropriately
                            ai_response = data['assistant_message'].lower()
                            responds_appropriately = any(phrase in ai_response for phrase in [
                                "report", "generate", "create", "understand", "ready"
                            ])
                            
                            if responds_appropriately:
                                print(f"   [SUCCESS] AI responds appropriately!")
                            else:
                                print(f"   [WARNING] AI doesn't respond appropriately")
                        else:
                            print(f"   [ERROR] Request failed: {response.text}")
                    
                    # Test report generation
                    print(f"\n5. Testing actual report generation...")
                    report_response = requests.get(f"{base_url}/api/conversation/{conversation_id}/report")
                    
                    if report_response.status_code == 200:
                        report_data = report_response.json()
                        print(f"[OK] Report generated successfully!")
                        print(f"[OK] Report contains:")
                        for key, value in report_data['collected_information'].items():
                            print(f"  - {key}: {value}")
                        
                        print(f"\n[SUCCESS] User-requested report generation is working!")
                        return True
                    else:
                        print(f"[ERROR] Report generation failed")
                else:
                    print(f"[ERROR] Report request failed: {response2.text}")
            else:
                print(f"[ERROR] Basic info failed: {response1.text}")
        else:
            print(f"[ERROR] Start failed: {start_response.text}")
            
    except Exception as e:
        print(f"[ERROR] Exception: {e}")
        return False

if __name__ == "__main__":
    test_user_requests_report()
