#!/usr/bin/env python3
"""
Minimal test to isolate the issue
"""

import sys
sys.path.append('.')

from app import extract_multi_information

def test_extraction():
    """Test the extraction function directly"""
    try:
        print("Testing extraction function...")
        result = extract_multi_information("My name is John Smith")
        print(f"SUCCESS: Extraction completed")
        print(f"Personal info: {result.personal_info.names}")
        print(f"Incident details: {result.incident_details.descriptions}")
        return True
    except Exception as e:
        print(f"ERROR: Extraction failed: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    test_extraction()
