#!/usr/bin/env python3
"""
Startup script for the AI Harassment Reporting System
"""

import os
import sys
import uvicorn
from pathlib import Path

def main():
    """Main startup function"""
    print("AI Harassment Reporting System")
    print("=" * 40)
    
    # Check if we're in the right directory
    if not os.path.exists("app.py"):
        print("[ERROR] app.py not found. Please run this script from the Hackathon directory.")
        sys.exit(1)
    
    # Check if key.env exists
    if not os.path.exists("key.env"):
        print("[WARNING] key.env not found. Please copy key.env.template to key.env and configure your API keys.")
        print("   The application may not work without proper configuration.")
    
    # Check if data directory exists
    if not os.path.exists("data/harassment_form.json"):
        print("[ERROR] data/harassment_form.json not found. Please ensure the data directory is properly set up.")
        sys.exit(1)
    
    print("[OK] Starting AI Harassment Reporting System...")
    print("[OK] API will be available at: http://localhost:8000")
    print("[OK] API documentation at: http://localhost:8000/docs")
    print("[OK] Press Ctrl+C to stop the server")
    print()
    
    try:
        # Start the server
        uvicorn.run(
            "app:app",
            host="0.0.0.0",
            port=8000,
            reload=True,
            log_level="info"
        )
    except KeyboardInterrupt:
        print("\n[OK] Server stopped by user")
    except Exception as e:
        print(f"[ERROR] Error starting server: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
