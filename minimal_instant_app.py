#!/usr/bin/env python3
"""
MINIMAL INSTANT AI Harassment Reporting System
- No AI calls
- No database
- No complex logic
- Truly instantaneous
"""

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import json
import uuid
from datetime import datetime, timezone
from typing import Dict, Any

# Initialize FastAPI app
app = FastAPI(title="Minimal Instant AI Harassment Reporting System", version="1.0.0")

# Global memory - just a simple dictionary
CONVERSATIONS: Dict[str, Dict[str, Any]] = {}

class MessageRequest(BaseModel):
    conversation_id: str
    text: str

class StartRequest(BaseModel):
    user_id: str = "user"

@app.post("/start")
async def start_conversation(request: StartRequest):
    """Start a new conversation - INSTANT"""
    conversation_id = str(uuid.uuid4())
    
    # Initialize conversation in memory
    CONVERSATIONS[conversation_id] = {
        "conversation_id": conversation_id,
        "user_id": request.user_id,
        "messages": [],
        "collected_info": {},
        "created_at": datetime.now(timezone.utc).isoformat()
    }
    
    # Instant greeting
    greeting = "Hello! I'm here to help you file a harassment report. Please tell me your name and what happened."
    
    # Store initial message
    CONVERSATIONS[conversation_id]["messages"].append({
        "role": "assistant",
        "content": greeting,
        "timestamp": datetime.now(timezone.utc).isoformat()
    })
    
    return {
        "conversation_id": conversation_id,
        "assistant_message": greeting,
        "status": "active"
    }

@app.post("/message")
async def process_message(request: MessageRequest):
    """Process user message - INSTANT"""
    try:
        conversation = CONVERSATIONS.get(request.conversation_id)
        if not conversation:
            raise HTTPException(status_code=404, detail="Conversation not found")
        
        # Add user message
        conversation["messages"].append({
            "role": "user",
            "content": request.text,
            "timestamp": datetime.now(timezone.utc).isoformat()
        })
        
        # Instant info extraction
        collected_info = conversation.get("collected_info", {})
        text_lower = request.text.lower()
        
        # Extract basic info with simple patterns
        if "my name is" in text_lower:
            import re
            name_match = re.search(r"my name is ([A-Za-z\s]+)", request.text, re.IGNORECASE)
            if name_match:
                collected_info["name"] = name_match.group(1).strip()
        
        if "@" in request.text:
            import re
            email_match = re.search(r"([a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,})", request.text)
            if email_match:
                collected_info["email"] = email_match.group(1)
        
        if "work" in text_lower or "department" in text_lower:
            collected_info["department"] = "mentioned"
        
        if "harassment" in text_lower or "inappropriate" in text_lower:
            collected_info["incident"] = "reported"
        
        if "witness" in text_lower:
            collected_info["witnesses"] = "mentioned"
        
        # Update collected info
        conversation["collected_info"] = collected_info
        
        # Instant response based on collected info
        if len(collected_info) >= 4:
            ai_response = "Thank you for providing all the information. I have everything I need to generate your report. Would you like me to create the final report now?"
        elif "name" not in collected_info:
            ai_response = "Thank you for sharing. Could you please tell me your full name?"
        elif "email" not in collected_info:
            ai_response = "Thank you. Could you please provide your email address?"
        elif "incident" not in collected_info:
            ai_response = "Thank you. Could you please describe what happened?"
        elif "witness" not in collected_info:
            ai_response = "Thank you for the information. Were there any witnesses to the incident?"
        else:
            ai_response = "Thank you for sharing that information. Is there anything else you'd like to add?"
        
        # Store AI response
        conversation["messages"].append({
            "role": "assistant",
            "content": ai_response,
            "timestamp": datetime.now(timezone.utc).isoformat()
        })
        
        return {
            "conversation_id": request.conversation_id,
            "assistant_message": ai_response,
            "status": "active",
            "collected_info": collected_info
        }
        
    except Exception as e:
        print(f"Error: {e}")
        raise HTTPException(status_code=500, detail=f"Error: {str(e)}")

@app.get("/conversation/{conversation_id}/report")
async def generate_report(conversation_id: str):
    """Generate final report - INSTANT"""
    conversation = CONVERSATIONS.get(conversation_id)
    if not conversation:
        raise HTTPException(status_code=404, detail="Conversation not found")
    
    return {
        "report_id": str(uuid.uuid4()),
        "conversation_id": conversation_id,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "collected_information": conversation["collected_info"],
        "conversation_summary": conversation["messages"]
    }

@app.get("/")
async def root():
    """Simple root endpoint"""
    return {"message": "Minimal Instant AI Harassment Reporting System", "status": "running"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8004)
