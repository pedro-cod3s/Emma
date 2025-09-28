#!/usr/bin/env python3
"""
Test script for the AI Harassment Reporting System
"""

import sys
import os

# Add the current directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def test_imports():
    """Test if all modules can be imported"""
    try:
        print("Testing imports...")
        
        # Test basic imports
        import json
        import uuid
        import logging
        from datetime import datetime, timezone
        print("✓ Basic imports successful")
        
        # Test third-party imports
        from fastapi import FastAPI, HTTPException
        from pydantic import BaseModel
        from openai import OpenAI
        from dotenv import load_dotenv
        print("✓ Third-party imports successful")
        
        # Test local imports
        from db.client import connect
        print("✓ Database client import successful")
        
        # Test app import
        import app
        print("✓ Main app import successful")
        
        print("\n✅ All imports successful!")
        return True
        
    except ImportError as e:
        print(f"❌ Import error: {e}")
        return False
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        return False

def test_environment():
    """Test environment configuration"""
    try:
        print("\nTesting environment...")
        
        # Check if key.env exists
        if os.path.exists("key.env"):
            print("✓ key.env file found")
        else:
            print("⚠️  key.env file not found - using template")
            
        # Test environment loading
        from dotenv import load_dotenv
        load_dotenv("key.env")
        
        openai_key = os.getenv("OPENAI_API_KEY")
        if openai_key and openai_key != "your_openai_api_key_here":
            print("✓ OpenAI API key configured")
        else:
            print("⚠️  OpenAI API key not configured")
            
        weaviate_url = os.getenv("WEAVIATE_URL")
        if weaviate_url and weaviate_url != "your_weaviate_url_here":
            print("✓ Weaviate URL configured")
        else:
            print("⚠️  Weaviate URL not configured")
            
        return True
        
    except Exception as e:
        print(f"❌ Environment test error: {e}")
        return False

def test_data_files():
    """Test if required data files exist"""
    try:
        print("\nTesting data files...")
        
        # Check data directory
        if os.path.exists("data"):
            print("✓ data directory found")
        else:
            print("❌ data directory not found")
            return False
            
        # Check harassment form
        if os.path.exists("data/harassment_form.json"):
            print("✓ harassment_form.json found")
        else:
            print("❌ harassment_form.json not found")
            return False
            
        # Test JSON parsing
        import json
        with open("data/harassment_form.json", "r") as f:
            form_data = json.load(f)
            if "fields" in form_data:
                print(f"✓ Form has {len(form_data['fields'])} fields")
            else:
                print("❌ Form missing fields")
                return False
                
        return True
        
    except Exception as e:
        print(f"❌ Data files test error: {e}")
        return False

if __name__ == "__main__":
    print("AI Harassment Reporting System - Test Suite")
    print("=" * 50)
    
    tests = [
        test_imports,
        test_environment,
        test_data_files
    ]
    
    passed = 0
    total = len(tests)
    
    for test in tests:
        if test():
            passed += 1
        print()
    
    print("=" * 50)
    print(f"Tests passed: {passed}/{total}")
    
    if passed == total:
        print("🎉 All tests passed! The application should work correctly.")
    else:
        print("⚠️  Some tests failed. Please check the issues above.")
