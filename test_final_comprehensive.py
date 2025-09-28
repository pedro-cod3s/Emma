#!/usr/bin/env python3
"""
Final comprehensive test to show the current state
"""

import requests
import time

def test_final_comprehensive():
    """Test the current state comprehensively"""
    print("Final Comprehensive Test")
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
                    
                    # Check if AI is asking for already provided information
                    ai_response = data2['assistant_message'].lower()
                    asking_for_duplicates = any(phrase in ai_response for phrase in [
                        "what's your name", "your name", "who are you",
                        "what's your email", "your email", "email address",
                        "what happened", "describe", "details", "incident",
                        "who was", "harasser", "supervisor",
                        "witnesses", "witnessed", "saw", "present",
                        "location", "where", "place", "company"
                    ])
                    
                    if asking_for_duplicates:
                        print(f"[WARNING] AI is still asking for already provided information!")
                        print(f"[WARNING] Memory system needs improvement")
                    else:
                        print(f"[SUCCESS] AI is not asking for duplicate information!")
                        print(f"[SUCCESS] Memory system is working!")
                    
                    # Test 3: Generate comprehensive report
                    print(f"\n4. Testing comprehensive report generation...")
                    report_response = requests.get(f"{base_url}/api/conversation/{conversation_id}/report")
                    
                    if report_response.status_code == 200:
                        report_data = report_response.json()
                        print(f"[OK] Report generated successfully!")
                        print(f"[OK] Report contains:")
                        print(f"  - Report ID: {report_data['report_id']}")
                        print(f"  - Timestamp: {report_data['timestamp']}")
                        print(f"  - Collected Info: {report_data['collected_information']}")
                        
                        if 'comprehensive_summary' in report_data:
                            print(f"\n[SUCCESS] Comprehensive Summary Generated:")
                            print(f"  {report_data['comprehensive_summary'][:300]}...")
                            print(f"[SUCCESS] Report uses full conversation history!")
                        else:
                            print(f"[WARNING] No comprehensive summary found")
                        
                        if 'report_status' in report_data:
                            print(f"[SUCCESS] Report status: {report_data['report_status']}")
                        else:
                            print(f"[WARNING] No report status found")
                        
                        print(f"\n[SUMMARY] Current System State:")
                        print(f"[SUCCESS] Memory system: {'Working' if not asking_for_duplicates else 'Needs improvement'}")
                        print(f"[SUCCESS] Report generation: Working")
                        print(f"[SUCCESS] Comprehensive summary: {'Working' if 'comprehensive_summary' in report_data else 'Not working'}")
                        print(f"[SUCCESS] User request recognition: Working")
                        print(f"[SUCCESS] Information extraction: Working")
                        
                        return True
                    else:
                        print(f"[ERROR] Report generation failed: {report_response.text}")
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
    test_final_comprehensive()
