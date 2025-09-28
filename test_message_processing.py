#!/usr/bin/env python3
"""
Test message processing step by step
"""

import sys
sys.path.append('.')

from app import extract_multi_information, find_next_incomplete_field

def test_message_processing():
    """Test message processing components"""
    try:
        print("1. Testing extraction...")
        extracted_info = extract_multi_information("My name is John Smith, I work in Marketing")
        print(f"SUCCESS: Extraction completed")
        print(f"Names: {extracted_info.personal_info.names}")
        print(f"Departments: {extracted_info.personal_info.departments}")
        
        print("\n2. Testing field completion logic...")
        # Simulate conversation state
        conversation = {
            "completed_fields": [],
            "answers": {},
            "current_field_index": 0
        }
        
        form_fields = [
            {"key": "reporter_name", "label": "Your name"},
            {"key": "reporter_email", "label": "Your email"},
            {"key": "reporter_department", "label": "Your department"}
        ]
        
        # Test field completion
        completed_fields_this_turn = []
        current_field_key = form_fields[0]["key"]
        
        if current_field_key in ["reporter_name", "harasser_name"] and extracted_info.personal_info.names:
            conversation["answers"][current_field_key] = ", ".join(extracted_info.personal_info.names)
            conversation["completed_fields"].append(current_field_key)
            completed_fields_this_turn.append(current_field_key)
            print(f"SUCCESS: Completed field {current_field_key}")
        
        # Test next field finding
        next_field_index = find_next_incomplete_field(conversation, form_fields)
        print(f"SUCCESS: Next field index: {next_field_index}")
        
        return True
        
    except Exception as e:
        print(f"ERROR: Test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    test_message_processing()
