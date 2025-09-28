#!/usr/bin/env python3
"""
Test a simplified message endpoint
"""

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import uvicorn

app = FastAPI()

class MessageRequest(BaseModel):
    conversation_id: str
    text: str

@app.post("/test-message")
async def test_message(request: MessageRequest):
    """Simplified message endpoint for testing"""
    try:
        print(f"Processing message: {request.text}")
        
        # Import here to avoid circular imports
        from app import extract_multi_information
        
        # Test extraction
        extracted_info = extract_multi_information(request.text)
        print(f"Extraction successful: {extracted_info.personal_info.names}")
        
        return {
            "status": "success",
            "extracted_names": extracted_info.personal_info.names,
            "extracted_departments": extracted_info.personal_info.departments
        }
        
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8001)
