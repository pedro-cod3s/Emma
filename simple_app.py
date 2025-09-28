#!/usr/bin/env python3
"""
Simple AI Harassment Reporting System
- User sends message
- OpenAI processes everything and extracts key info
- App stores info and asks next question
"""

from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel
from openai import OpenAI
from dotenv import load_dotenv
import os
import json
import uuid
from datetime import datetime, timezone
from typing import Dict, Any, List

# Load environment variables
load_dotenv("key.env")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
if not OPENAI_API_KEY:
    raise RuntimeError("OPENAI_API_KEY missing in key.env")

# Initialize OpenAI client
openai_client = OpenAI(api_key=OPENAI_API_KEY)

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

def call_openai(messages: List[Dict[str, str]], temperature: float = 0.7) -> str:
    """Call OpenAI API"""
    try:
        response = openai_client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=messages,
            temperature=temperature
        )
        return response.choices[0].message.content
    except Exception as e:
        print(f"OpenAI API error: {e}")
        return "I apologize, but I'm having trouble processing your message right now. Please try again."

def extract_and_respond(conversation: Dict[str, Any], user_message: str) -> Dict[str, Any]:
    """Extract information and generate response using OpenAI"""
    
    # Build conversation context
    conversation_history = []
    for msg in conversation.get("messages", []):
        conversation_history.append(f"{msg['role']}: {msg['content']}")
    
    # Get current collected information
    current_info = conversation.get("collected_info", {})
    
    # Create comprehensive prompt
    prompt = f"""
You are Ana, an empathetic AI assistant helping someone file a harassment report. 

CONVERSATION HISTORY:
{chr(10).join(conversation_history) if conversation_history else "This is the start of the conversation."}

NEW MESSAGE FROM USER:
{user_message}

YOUR TASK:
1. Extract any new information from the user's message
2. Update the collected information (keep existing info + add new info)
3. Ask the next question to continue gathering information

FORM FIELDS TO COLLECT:
{json.dumps([{"key": f["key"], "label": f["label"]} for f in FORM_FIELDS], indent=2)}

CURRENTLY COLLECTED INFORMATION (DO NOT LOSE THIS):
{json.dumps(current_info, indent=2)}

INSTRUCTIONS:
- Be empathetic and supportive
- Extract any new information from the user's message
- MERGE new information with existing collected information
- Ask ONE specific question for the next missing piece of information
- If all information is collected, ask if they want to generate the final report
- Always end with a question to continue the conversation
- IMPORTANT: Preserve all previously collected information

RESPOND WITH JSON IN THIS EXACT FORMAT:
{{
    "extracted_info": {{
        "reporter_name": "extracted name or existing value or null",
        "reporter_email": "extracted email or existing value or null", 
        "reporter_department": "extracted department or existing value or null",
        "incident_date": "extracted date or existing value or null",
        "incident_location": "extracted location or existing value or null",
        "incident_description": "extracted description or existing value or null",
        "harassment_type": "extracted type or existing value or null",
        "harasser_name": "extracted harasser name or existing value or null",
        "witnesses": "extracted witnesses or existing value or null",
        "impact_description": "extracted impact or existing value or null",
        "anonymity_preference": "extracted preference or existing value or null"
    }},
    "next_question": "Your empathetic question for the user",
    "is_complete": false
}}

Return ONLY the JSON, no other text.
"""

    messages = [{"role": "user", "content": prompt}]
    response = call_openai(messages, temperature=0.3)
    
    # Clean response
    response = response.strip()
    if response.startswith("```json"):
        response = response[7:]
    if response.endswith("```"):
        response = response[:-3]
    response = response.strip()
    
    try:
        return json.loads(response)
    except json.JSONDecodeError:
        # Fallback if JSON parsing fails
        return {
            "extracted_info": current_info,  # Keep existing info
            "next_question": "Thank you for sharing that. Could you tell me more about what happened?",
            "is_complete": False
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
    greeting_prompt = """
You are Ana, an empathetic AI assistant helping someone file a harassment report. 

Generate a warm, supportive greeting that:
- Acknowledges their courage in coming forward
- Explains you'll help them through the process
- Asks for their full name to start

Keep it brief but compassionate.
"""
    
    messages = [{"role": "user", "content": greeting_prompt}]
    greeting = call_openai(messages, temperature=0.8)
    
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
        result = extract_and_respond(conversation, request.text)
        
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
            "answers": conversation["collected_info"]  # Add this for compatibility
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
    uvicorn.run(app, host="0.0.0.0", port=8000)
