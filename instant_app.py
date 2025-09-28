#!/usr/bin/env python3
"""
INSTANT AI Harassment Reporting System
- No database
- No complex extraction
- Just OpenAI + memory
- Instant responses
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
app = FastAPI(title="Instant AI Harassment Reporting System", version="1.0.0")

# Global memory - just a simple dictionary
CONVERSATIONS: Dict[str, Dict[str, Any]] = {}

class MessageRequest(BaseModel):
    conversation_id: str
    text: str

class StartRequest(BaseModel):
    user_id: str = "user"

def call_openai(messages: list, temperature: float = 0.7) -> str:
    """Call OpenAI API - simple and fast"""
    try:
        response = openai_client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=messages,
            temperature=temperature,
            max_tokens=500
        )
        return response.choices[0].message.content
    except Exception as e:
        return f"I apologize, but I'm having trouble processing your message right now. Please try again."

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
    
    # Simple greeting - no AI call needed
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
    """Process user message - INSTANT with single AI call"""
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
        
        # Build simple prompt
        conversation_history = []
        for msg in conversation["messages"][-6:]:  # Last 6 messages only
            conversation_history.append(f"{msg['role']}: {msg['content']}")
        
        # Simple prompt - no complex extraction
        prompt = f"""
You are Ana, an empathetic AI assistant helping someone file a harassment report.

Conversation:
{chr(10).join(conversation_history)}

Instructions:
- Be empathetic and supportive
- Extract key information from the user's message
- Ask ONE specific question for the next missing piece of information
- Keep responses short and clear
- If you have enough information, ask if they want to generate the final report

Respond naturally and helpfully.
"""

        # Single AI call
        messages = [{"role": "user", "content": prompt}]
        ai_response = call_openai(messages, temperature=0.7)
        
        # Store AI response
        conversation["messages"].append({
            "role": "assistant",
            "content": ai_response,
            "timestamp": datetime.now(timezone.utc).isoformat()
        })
        
        # Simple info extraction (just basic keywords)
        collected_info = conversation.get("collected_info", {})
        
        # Extract basic info with simple patterns
        text_lower = request.text.lower()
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
    return {"message": "Instant AI Harassment Reporting System", "status": "running"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8002)
