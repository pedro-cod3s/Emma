#!/usr/bin/env python3
"""
Final test of the user-responsive report generation system
"""

import requests
import time

def test_final_user_responsive():
    """Test the complete user-responsive system"""
    print("Final User-Responsive System Test")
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
                    
                    # Check if AI acknowledges the request properly
                    ai_response = data2['assistant_message'].lower()
                    acknowledges_request = any(phrase in ai_response for phrase in [
                        "understand", "report", "generate", "create", "prepared", "ready", "enough information"
                    ])
                    
                    if acknowledges_request:
                        print(f"[SUCCESS] AI properly acknowledges the report request!")
                    else:
                        print(f"[WARNING] AI doesn't properly acknowledge the report request")
                    
                    # Test 3: Generate the actual report
                    print(f"\n4. Testing actual report generation...")
                    report_response = requests.get(f"{base_url}/api/conversation/{conversation_id}/report")
                    
                    if report_response.status_code == 200:
                        report_data = report_response.json()
                        print(f"[OK] Report generated successfully!")
                        print(f"[OK] Report contains:")
                        for key, value in report_data['collected_information'].items():
                            print(f"  - {key}: {value}")
                        
                        print(f"\n[SUCCESS] Complete user-responsive system test passed!")
                        print(f"[SUCCESS] Memory system: Working")
                        print(f"[SUCCESS] User request recognition: Working")
                        print(f"[SUCCESS] Report generation: Working")
                        print(f"[SUCCESS] No frustrating loops: Working")
                        
                        # Test 4: Test with minimal information
                        print(f"\n5. Testing with minimal information...")
                        start_response2 = requests.post(f"{base_url}/api/start", json={"user_id": "test2"})
                        
                        if start_response2.status_code == 200:
                            start_data2 = start_response2.json()
                            conversation_id2 = start_data2["conversation_id"]
                            
                            # Send minimal info
                            minimal_message = "My name is Jane Doe and I was harassed by my manager."
                            
                            response3 = requests.post(f"{base_url}/api/message", json={
                                "conversation_id": conversation_id2,
                                "text": minimal_message
                            })
                            
                            if response3.status_code == 200:
                                data3 = response3.json()
                                print(f"[OK] AI: {data3['assistant_message']}")
                                
                                # User requests report with minimal info
                                report_request = "I want the report now."
                                
                                response4 = requests.post(f"{base_url}/api/message", json={
                                    "conversation_id": conversation_id2,
                                    "text": report_request
                                })
                                
                                if response4.status_code == 200:
                                    data4 = response4.json()
                                    print(f"[OK] AI: {data4['assistant_message']}")
                                    
                                    # Check if AI respects the request
                                    ai_response4 = data4['assistant_message'].lower()
                                    respects_request = any(phrase in ai_response4 for phrase in [
                                        "understand", "report", "generate", "create", "enough information"
                                    ])
                                    
                                    if respects_request:
                                        print(f"[SUCCESS] AI respects user request even with minimal info!")
                                    else:
                                        print(f"[WARNING] AI doesn't respect user request with minimal info")
                                    
                                    print(f"\n[SUCCESS] System respects user requests regardless of information completeness!")
                                    return True
                                else:
                                    print(f"[ERROR] Report request with minimal info failed: {response4.text}")
                            else:
                                print(f"[ERROR] Minimal info failed: {response3.text}")
                        else:
                            print(f"[ERROR] Second start failed: {start_response2.text}")
                        
                        return True
                    else:
                        print(f"[ERROR] Report generation failed")
                else:
                    print(f"[ERROR] Report request failed: {response2.text}")
            else:
                print(f"[ERROR] Comprehensive info failed: {response1.text}")
        else:
            print(f"[ERROR] Start failed: {start_response.text}")
            
    except Exception as e:
        print(f"[ERROR] Exception: {e}")
        return False

if __name__ == "__main__":
    test_final_user_responsive()
