#!/usr/bin/env python3
"""
Test the minimal instant app - truly instantaneous
"""

import requests
import time

def test_minimal_instant():
    """Test the minimal instant app"""
    print("Testing MINIMAL INSTANT App")
    print("=" * 35)
    
    base_url = "http://localhost:8004"
    
    try:
        # Start conversation
        print("1. Starting conversation...")
        start_time = time.time()
        start_response = requests.post(f"{base_url}/start", json={"user_id": "test"})
        start_duration = time.time() - start_time
        
        if start_response.status_code == 200:
            start_data = start_response.json()
            conversation_id = start_data["conversation_id"]
            print(f"[OK] SUCCESS: {start_duration:.4f}s")
            print(f"AI: {start_data['assistant_message']}")
            
            # Send message
            print(f"\n2. Sending message...")
            message_time = time.time()
            message_response = requests.post(f"{base_url}/message", json={
                "conversation_id": conversation_id,
                "text": "My name is John Smith, I work in Marketing at ABC Company, my email is john@abc.com, and last Tuesday my supervisor Sarah made inappropriate comments about my appearance in the conference room."
            })
            message_duration = time.time() - message_time
            
            if message_response.status_code == 200:
                message_data = message_response.json()
                print(f"[OK] SUCCESS: {message_duration:.4f}s")
                print(f"AI: {message_data['assistant_message']}")
                print(f"Collected: {message_data['collected_info']}")
                
                # Send follow-up
                print(f"\n3. Sending follow-up...")
                follow_time = time.time()
                follow_response = requests.post(f"{base_url}/message", json={
                    "conversation_id": conversation_id,
                    "text": "It was sexual harassment - she made comments about my body and clothes in front of other colleagues."
                })
                follow_duration = time.time() - follow_time
                
                if follow_response.status_code == 200:
                    follow_data = follow_response.json()
                    print(f"[OK] SUCCESS: {follow_duration:.4f}s")
                    print(f"AI: {follow_data['assistant_message']}")
                    print(f"Collected: {follow_data['collected_info']}")
                    
                    # Generate report
                    print(f"\n4. Generating report...")
                    report_time = time.time()
                    report_response = requests.get(f"{base_url}/conversation/{conversation_id}/report")
                    report_duration = time.time() - report_time
                    
                    if report_response.status_code == 200:
                        report_data = report_response.json()
                        print(f"[OK] SUCCESS: {report_duration:.4f}s")
                        print(f"Report ID: {report_data['report_id']}")
                        print(f"Info: {report_data['collected_information']}")
                        
                        total_time = start_duration + message_duration + follow_duration + report_duration
                        print(f"\n[SUCCESS] TOTAL TIME: {total_time:.4f}s - TRULY INSTANT!")
                        print(f"[SUCCESS] Average per request: {total_time/4:.4f}s")
                        print(f"[SUCCESS] No AI calls - pure speed!")
                        return True
                    else:
                        print(f"[ERROR] Report Error: {report_response.text}")
                else:
                    print(f"[ERROR] Follow-up Error: {follow_response.text}")
            else:
                print(f"[ERROR] Message Error: {message_response.text}")
        else:
            print(f"[ERROR] Start Error: {start_response.text}")
            
    except Exception as e:
        print(f"[ERROR] Exception: {e}")
        return False

if __name__ == "__main__":
    test_minimal_instant()
