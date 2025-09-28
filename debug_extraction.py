#!/usr/bin/env python3
"""
Debug script to test extraction functions directly
"""

import sys
import os
import json
from datetime import datetime, timezone

# Add the current directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Import the extraction functions
from app import extract_multi_information, extract_personal_information, extract_incident_details, extract_emotional_content, extract_safety_concerns_detailed

def test_extraction_functions():
    """Test extraction functions directly"""
    print("Testing Multi-Information Extraction Functions")
    print("=" * 50)
    
    # Test text with multiple types of information
    test_text = "Hi, I'm Sarah Johnson from the Marketing department. My email is sarah.johnson@company.com. Last Tuesday at 2:30 PM in the conference room, my supervisor John Smith made inappropriate comments about my appearance. This is clearly sexual harassment and I'm feeling very anxious and scared about this situation."
    
    print(f"Test text: {test_text}")
    print("\n" + "=" * 50)
    
    try:
        # Test individual extraction functions
        print("\n1. Testing Personal Information Extraction...")
        personal_info = extract_personal_information(test_text)
        print(f"   Names: {personal_info.names}")
        print(f"   Emails: {personal_info.emails}")
        print(f"   Departments: {personal_info.departments}")
        print(f"   Job titles: {personal_info.job_titles}")
        
        print("\n2. Testing Incident Details Extraction...")
        incident_details = extract_incident_details(test_text)
        print(f"   Dates: {incident_details.dates}")
        print(f"   Times: {incident_details.times}")
        print(f"   Locations: {incident_details.locations}")
        print(f"   Harassment types: {incident_details.harassment_types}")
        print(f"   Harasser names: {incident_details.harasser_names}")
        print(f"   Descriptions: {incident_details.descriptions}")
        
        print("\n3. Testing Emotional Content Extraction...")
        emotional_content = extract_emotional_content(test_text)
        print(f"   Emotions: {emotional_content.emotions}")
        print(f"   Intensity scores: {emotional_content.intensity_scores}")
        print(f"   Distress indicators: {emotional_content.distress_indicators}")
        
        print("\n4. Testing Safety Concerns Extraction...")
        safety_concerns = extract_safety_concerns_detailed(test_text)
        print(f"   Immediate threats: {safety_concerns.immediate_threats}")
        print(f"   Self-harm indicators: {safety_concerns.self_harm_indicators}")
        print(f"   Violence mentions: {safety_concerns.violence_mentions}")
        
        print("\n5. Testing Multi-Information Extraction...")
        extracted_info = extract_multi_information(test_text)
        print(f"   Confidence scores: {extracted_info.confidence_scores}")
        print(f"   Extraction timestamp: {extracted_info.extraction_timestamp}")
        
        print("\n" + "=" * 50)
        print("SUCCESS: All extraction functions are working!")
        return True
        
    except Exception as e:
        print(f"ERROR: Extraction failed with error: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    test_extraction_functions()
