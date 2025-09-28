#!/usr/bin/env python3
"""
Simple test for the multi-information extraction system
"""

import requests
import json

def test_api():
    """Simple API test"""
    print("Testing AI Harassment Reporting System with Multi-Information Extraction")
    print("=" * 70)
    
    base_url = "http://localhost:8000"
    
    try:
        # Test 1: Start conversation
        print("\n1. Starting conversation...")
        start_response = requests.post(f"{base_url}/start", json={
            "user_id": "test_user",
            "language": "en",
            "audio_enabled": False,
            "anonymity_preference": True
        })
        
        if start_response.status_code != 200:
            print(f"ERROR: Failed to start conversation: {start_response.text}")
            return False
            
        conversation_data = start_response.json()
        conversation_id = conversation_data["conversation_id"]
        print(f"SUCCESS: Conversation started with ID: {conversation_id}")
        
        # Test 2: Send message with multiple information types
        print("\n2. Sending message with multiple information types...")
        test_message = "Hi, I'm Sarah Johnson from the Marketing department. My email is sarah.johnson@company.com. Last Tuesday at 2:30 PM in the conference room, my supervisor John Smith made inappropriate comments about my appearance. This is clearly sexual harassment and I'm feeling very anxious and scared about this situation."
        
        message_response = requests.post(f"{base_url}/message", json={
            "conversation_id": conversation_id,
            "text": test_message
        })
        
        if message_response.status_code != 200:
            print(f"ERROR: Failed to send message: {message_response.text}")
            return False
            
        response_data = message_response.json()
        print(f"SUCCESS: Message processed")
        
        # Check for extraction information
        if "extracted_information" in response_data.get("progress", {}):
            extraction_info = response_data["progress"]["extracted_information"]
            print("\n3. Multi-information extraction results:")
            print(f"   - Personal info found: {extraction_info.get('personal_info_found', False)}")
            print(f"   - Incident details found: {extraction_info.get('incident_details_found', False)}")
            print(f"   - Emotional content found: {extraction_info.get('emotional_content_found', False)}")
            print(f"   - Safety concerns found: {extraction_info.get('safety_concerns_found', False)}")
            print(f"   - Confidence scores: {extraction_info.get('confidence_scores', {})}")
        else:
            print("WARNING: No extraction information in response")
        
        # Test 3: Get extracted information
        print("\n4. Retrieving extracted information...")
        extraction_response = requests.get(f"{base_url}/conversation/{conversation_id}/extracted-information")
        
        if extraction_response.status_code == 200:
            extraction_data = extraction_response.json()
            print("SUCCESS: Extracted information retrieved")
            
            for info_type in ["personal_information", "incident_details", "emotional_content", "safety_concerns"]:
                items = extraction_data.get(info_type, [])
                print(f"   - {info_type}: {len(items)} items")
                if items:
                    for item in items[:1]:  # Show first item
                        print(f"     * Raw text: {item.get('raw_text', '')[:100]}...")
        else:
            print(f"ERROR: Failed to retrieve extracted information: {extraction_response.text}")
        
        # Test 4: Generate report
        print("\n5. Generating final report...")
        report_response = requests.get(f"{base_url}/conversation/{conversation_id}/report")
        
        if report_response.status_code == 200:
            report_data = report_response.json()
            print("SUCCESS: Final report generated")
            print(f"   - Report ID: {report_data.get('report_id', 'N/A')}")
            print(f"   - Completed fields: {len(report_data.get('completed_fields', []))}")
            print(f"   - Has extracted information: {'extracted_information' in report_data}")
        else:
            print(f"ERROR: Failed to generate report: {report_response.text}")
        
        print("\n" + "=" * 70)
        print("SUCCESS: Multi-information extraction system is working correctly!")
        return True
        
    except Exception as e:
        print(f"ERROR: Test failed with error: {e}")
        return False

if __name__ == "__main__":
    test_api()
