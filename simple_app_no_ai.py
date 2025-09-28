#!/usr/bin/env python3
"""
Simple AI Harassment Reporting System - No AI version for testing
"""

from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel
import json
import uuid
from datetime import datetime, timezone
from typing import Dict, Any, List

# Initialize FastAPI app
app = FastAPI(title="Simple AI Harassment Reporting System", version="1.0.0")

# Mount static files
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

# Global state for conversations
CONVERSATIONS: Dict[str, Dict[str, Any]] = {}

# Form fields to collect
FORM_FIELDS = [
    {"key": "reporter_name", "label": "Your full name"},
    {"key": "reporter_email", "label": "Your email address"},
    {"key": "reporter_department", "label": "Your department or team"},
    {"key": "incident_date", "label": "Date(s) when the incident occurred"},
    {"key": "incident_location", "label": "Where the incident took place"},
    {"key": "incident_description", "label": "Description of what happened"},
    {"key": "harassment_type", "label": "Type of harassment (verbal, physical, etc.)"},
    {"key": "harasser_name", "label": "Name of the person who harassed you"},
    {"key": "witnesses", "label": "Names of any witnesses"},
    {"key": "impact_description", "label": "How this has affected you"},
    {"key": "anonymity_preference", "label": "Do you want to remain anonymous?"}
]

class MessageRequest(BaseModel):
    conversation_id: str
    text: str

class StartRequest(BaseModel):
    user_id: str
    language: str = "en"

def simple_extract_and_respond(conversation: Dict[str, Any], user_message: str) -> Dict[str, Any]:
    """Simple extraction without AI - just for testing"""
    
    # Get current collected information
    current_info = conversation.get("collected_info", {})
    
    # Simple keyword-based extraction
    extracted_info = current_info.copy()
    
    # Extract name (simple pattern)
    if "my name is" in user_message.lower():
        import re
        name_match = re.search(r"my name is ([A-Za-z\s]+)", user_message, re.IGNORECASE)
        if name_match:
            extracted_info["reporter_name"] = name_match.group(1).strip()
    
    # Extract email
    if "@" in user_message:
        import re
        email_match = re.search(r"([a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,})", user_message)
        if email_match:
            extracted_info["reporter_email"] = email_match.group(1)
    
    # Extract department
    if "work in" in user_message.lower() or "department" in user_message.lower():
        import re
        dept_match = re.search(r"(?:work in|department)\s+([A-Za-z\s]+)", user_message, re.IGNORECASE)
        if dept_match:
            extracted_info["reporter_department"] = dept_match.group(1).strip()
    
    # Extract incident details
    if "tuesday" in user_message.lower() or "monday" in user_message.lower() or "wednesday" in user_message.lower():
        extracted_info["incident_date"] = "last week"
    
    if "conference room" in user_message.lower() or "office" in user_message.lower():
        extracted_info["incident_location"] = "office"
    
    if "inappropriate" in user_message.lower() or "harassment" in user_message.lower():
        extracted_info["incident_description"] = "inappropriate behavior"
        extracted_info["harassment_type"] = "sexual harassment"
    
    if "supervisor" in user_message.lower() or "boss" in user_message.lower():
        extracted_info["harasser_name"] = "supervisor"
    
    # Generate next question
    completed_fields = len([k for k, v in extracted_info.items() if v and v != "null"])
    
    if completed_fields < 3:
        next_question = "Thank you for sharing that. Could you tell me more about what happened?"
    elif completed_fields < 6:
        next_question = "Thank you for that information. Could you tell me more about the incident details?"
    else:
        next_question = "Thank you for providing that information. Is there anything else you'd like to add?"
    
    return {
        "extracted_info": extracted_info,
        "next_question": next_question,
        "is_complete": completed_fields >= 8
    }

@app.get("/", response_class=HTMLResponse)
async def root(request):
    """Serve the main web interface"""
    return templates.TemplateResponse("index.html", {"request": request})

@app.post("/start")
async def start_conversation(request: StartRequest):
    """Start a new conversation"""
    conversation_id = str(uuid.uuid4())
    
    # Initialize conversation
    CONVERSATIONS[conversation_id] = {
        "conversation_id": conversation_id,
        "user_id": request.user_id,
        "language": request.language,
        "messages": [],
        "collected_info": {},
        "created_at": datetime.now(timezone.utc).isoformat()
    }
    
    # Generate initial greeting
    greeting = "Hello! I'm here to help you file a harassment report. Please tell me your full name to start."
    
    # Store initial message
    CONVERSATIONS[conversation_id]["messages"].append({
        "role": "assistant",
        "content": greeting,
        "timestamp": datetime.now(timezone.utc).isoformat()
    })
    
    return {
        "conversation_id": conversation_id,
        "assistant_message": greeting,
        "status": "active",
        "progress": {
            "current_field": "reporter_name",
            "total_fields": len(FORM_FIELDS),
            "completed": 0
        }
    }

@app.post("/message")
async def process_message(request: MessageRequest):
    """Process user message and generate response"""
    try:
        conversation = CONVERSATIONS.get(request.conversation_id)
        if not conversation:
            raise HTTPException(status_code=404, detail="Conversation not found")
        
        # Add user message to conversation
        conversation["messages"].append({
            "role": "user",
            "content": request.text,
            "timestamp": datetime.now(timezone.utc).isoformat()
        })
        
        # Extract information and generate response
        result = simple_extract_and_respond(conversation, request.text)
        
        # Update collected information (merge new with existing)
        for key, value in result["extracted_info"].items():
            if value and value != "null" and value.strip():
                conversation["collected_info"][key] = value
        
        # Add assistant response to conversation
        conversation["messages"].append({
            "role": "assistant",
            "content": result["next_question"],
            "timestamp": datetime.now(timezone.utc).isoformat()
        })
        
        # Calculate progress
        completed_fields = len([k for k, v in conversation["collected_info"].items() if v and v != "null"])
        
        return {
            "conversation_id": request.conversation_id,
            "assistant_message": result["next_question"],
            "status": "completed" if result["is_complete"] else "active",
            "progress": {
                "current_field": "next_field",
                "total_fields": len(FORM_FIELDS),
                "completed": completed_fields
            },
            "collected_info": conversation["collected_info"],
            "answers": conversation["collected_info"]
        }
    except Exception as e:
        print(f"Error processing message: {e}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Failed to process message: {str(e)}")

@app.get("/conversation/{conversation_id}/report")
async def generate_report(conversation_id: str):
    """Generate final report"""
    conversation = CONVERSATIONS.get(conversation_id)
    if not conversation:
        raise HTTPException(status_code=404, detail="Conversation not found")
    
    return {
        "report_id": str(uuid.uuid4()),
        "conversation_id": conversation_id,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "answers": conversation["collected_info"],
        "collected_information": conversation["collected_info"],
        "conversation_summary": conversation["messages"],
        "completed_fields": [k for k, v in conversation["collected_info"].items() if v and v != "null"]
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)
