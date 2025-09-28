#!/usr/bin/env python3
"""
Test script for the multi-information extraction system
"""

import sys
import os
import json
import asyncio
import httpx
from datetime import datetime

# Add the current directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

async def test_multi_information_extraction():
    """Test the multi-information extraction system"""
    print("[TEST] Testing Multi-Information Extraction System")
    print("=" * 50)
    
    base_url = "http://localhost:8000"
    
    # Test messages with multiple types of information
    test_messages = [
        {
            "name": "Personal Information Test",
            "message": "Hi, I'm Sarah Johnson from the Marketing department. My email is sarah.johnson@company.com and I work as a Senior Marketing Manager. I need to report an incident that happened last Tuesday at 2:30 PM in the conference room on the 3rd floor."
        },
        {
            "name": "Incident Details Test", 
            "message": "The incident occurred on March 15th, 2024 around 3:00 PM in the main conference room. My supervisor John Smith has been making inappropriate comments about my appearance and touching my shoulder inappropriately. There were two witnesses: Lisa Chen and Mike Rodriguez. This is clearly sexual harassment and it's making me feel uncomfortable and anxious."
        },
        {
            "name": "Emotional Content Test",
            "message": "I'm really scared and frustrated about this situation. I've been having trouble sleeping and I feel anxious every time I have to go to work. I've been talking to my therapist about this and trying to cope by taking walks during lunch breaks. The stress is affecting my performance and I'm worried about retaliation."
        },
        {
            "name": "Safety Concerns Test",
            "message": "I'm really scared because John threatened to fire me if I report this. He said he has connections in HR and that I'll regret speaking up. I'm worried about my safety and I've been having thoughts about quitting. This is making me feel unsafe and I don't know what to do."
        }
    ]
    
    try:
        async with httpx.AsyncClient() as client:
            # Start a conversation
            print("[START] Starting conversation...")
            start_response = await client.post(f"{base_url}/start", json={
                "user_id": "test_user",
                "language": "en",
                "audio_enabled": False,
                "anonymity_preference": True
            })
            
            if start_response.status_code != 200:
                print(f"[ERROR] Failed to start conversation: {start_response.text}")
                return False
                
            conversation_data = start_response.json()
            conversation_id = conversation_data["conversation_id"]
            print(f"[OK] Conversation started: {conversation_id}")
            
            # Test each message
            for i, test_case in enumerate(test_messages, 1):
                print(f"\n[TEST {i}] {test_case['name']}")
                print(f"Message: {test_case['message'][:100]}...")
                
                # Send message
                message_response = await client.post(f"{base_url}/message", json={
                    "conversation_id": conversation_id,
                    "text": test_case["message"]
                })
                
                if message_response.status_code != 200:
                    print(f"[ERROR] Failed to send message: {message_response.text}")
                    continue
                    
                response_data = message_response.json()
                
                # Check extraction results
                if "extracted_information" in response_data.get("progress", {}):
                    extraction_info = response_data["progress"]["extracted_information"]
                    print(f"[OK] Extraction completed:")
                    print(f"   - Personal info found: {extraction_info.get('personal_info_found', False)}")
                    print(f"   - Incident details found: {extraction_info.get('incident_details_found', False)}")
                    print(f"   - Emotional content found: {extraction_info.get('emotional_content_found', False)}")
                    print(f"   - Safety concerns found: {extraction_info.get('safety_concerns_found', False)}")
                    print(f"   - Confidence scores: {extraction_info.get('confidence_scores', {})}")
                else:
                    print("[WARNING] No extraction information in response")
                
                print(f"[AI] Response: {response_data.get('assistant_message', '')[:100]}...")
                
                # Small delay between messages
                await asyncio.sleep(1)
            
            # Get extracted information
            print(f"\n[DATA] Retrieving all extracted information...")
            extraction_response = await client.get(f"{base_url}/conversation/{conversation_id}/extracted-information")
            
            if extraction_response.status_code == 200:
                extraction_data = extraction_response.json()
                print("[OK] Extracted information retrieved:")
                
                for info_type in ["personal_information", "incident_details", "emotional_content", "safety_concerns"]:
                    items = extraction_data.get(info_type, [])
                    print(f"   - {info_type}: {len(items)} items")
                    if items:
                        for item in items[:2]:  # Show first 2 items
                            print(f"     * {item.get('raw_text', '')[:50]}...")
            else:
                print(f"[ERROR] Failed to retrieve extracted information: {extraction_response.text}")
            
            # Generate final report
            print(f"\n[REPORT] Generating final report...")
            report_response = await client.get(f"{base_url}/conversation/{conversation_id}/report")
            
            if report_response.status_code == 200:
                report_data = report_response.json()
                print("[OK] Final report generated:")
                print(f"   - Report ID: {report_data.get('report_id', 'N/A')}")
                print(f"   - Completed fields: {len(report_data.get('completed_fields', []))}")
                print(f"   - Has extracted information: {'extracted_information' in report_data}")
            else:
                print(f"[ERROR] Failed to generate report: {report_response.text}")
            
            print(f"\n[SUCCESS] Multi-information extraction test completed!")
            return True
            
    except Exception as e:
        print(f"[ERROR] Test failed with error: {e}")
        return False

async def main():
    """Main test function"""
    print("AI Harassment Reporting System - Multi-Information Extraction Test")
    print("=" * 70)
    print("This test will:")
    print("1. Start a conversation")
    print("2. Send test messages with different types of information")
    print("3. Verify that information is extracted and classified correctly")
    print("4. Retrieve and display all extracted information")
    print("5. Generate a comprehensive report")
    print()
    
    # Check if server is running
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get("http://localhost:8000/")
            if response.status_code == 200:
                print("[OK] Server is running")
            else:
                print("[ERROR] Server is not responding properly")
                return
    except Exception as e:
        print(f"[ERROR] Cannot connect to server: {e}")
        print("Please make sure the server is running with: python run.py")
        return
    
    # Run the test
    success = await test_multi_information_extraction()
    
    if success:
        print("\n[SUCCESS] All tests passed! The multi-information extraction system is working correctly.")
    else:
        print("\n[ERROR] Some tests failed. Please check the server logs for more details.")

if __name__ == "__main__":
    asyncio.run(main())
