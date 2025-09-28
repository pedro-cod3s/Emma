#!/usr/bin/env python3
"""
ULTRA INSTANT AI Harassment Reporting System
- No database
- No complex extraction
- Minimal AI calls
- Ultra fast responses
"""

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from openai import OpenAI
from dotenv import load_dotenv
import os
import json
import uuid
from datetime import datetime, timezone
from typing import Dict, Any

# Load environment variables
load_dotenv("key.env")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
if not OPENAI_API_KEY:
    raise RuntimeError("OPENAI_API_KEY missing in key.env")

# Initialize OpenAI client
openai_client = OpenAI(api_key=OPENAI_API_KEY)

# Initialize FastAPI app
app = FastAPI(title="Ultra Instant AI Harassment Reporting System", version="1.0.0")

# Global memory - just a simple dictionary
CONVERSATIONS: Dict[str, Dict[str, Any]] = {}

class MessageRequest(BaseModel):
    conversation_id: str
    text: str

class StartRequest(BaseModel):
    user_id: str = "user"

def call_openai(messages: list, temperature: float = 0.7) -> str:
    """Call OpenAI API - ultra fast"""
    try:
        response = openai_client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=messages,
            temperature=temperature,
            max_tokens=300
        )
        return response.choices[0].message.content
    except Exception as e:
        return "I'm here to help. Please tell me more about what happened."

@app.post("/start")
async def start_conversation(request: StartRequest):
    """Start a new conversation - ULTRA INSTANT"""
    conversation_id = str(uuid.uuid4())
    
    # Initialize conversation in memory
    CONVERSATIONS[conversation_id] = {
        "conversation_id": conversation_id,
        "user_id": request.user_id,
        "messages": [],
        "collected_info": {},
        "created_at": datetime.now(timezone.utc).isoformat()
    }
    
    # Ultra simple greeting - no AI call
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
    """Process user message - ULTRA INSTANT"""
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
        
        # Ultra simple info extraction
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
        
        # Ultra simple AI response - only if we have enough info
        if len(collected_info) >= 3:
            # We have enough info, ask for final details
            ai_response = "Thank you for sharing that information. Do you want me to generate the final report now?"
        else:
            # Need more info, ask specific question
            if "name" not in collected_info:
                ai_response = "Thank you for sharing. Could you please tell me your full name?"
            elif "email" not in collected_info:
                ai_response = "Thank you. Could you please provide your email address?"
            elif "incident" not in collected_info:
                ai_response = "Thank you. Could you please describe what happened?"
            else:
                ai_response = "Thank you for the information. Are there any witnesses to the incident?"
        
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
    """Generate final report - ULTRA INSTANT"""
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
    return {"message": "Ultra Instant AI Harassment Reporting System", "status": "running"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8003)
