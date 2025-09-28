#!/usr/bin/env python3
"""
Hybrid Audio/Video Harassment Report Assistant
Uses Beyond Presence for avatars + Web Speech API for audio
"""

import os
import json
import re
import uuid
import time
import requests
from datetime import datetime, timezone
from typing import Dict, Any, List
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import HTMLResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel
import openai
from dotenv import load_dotenv

# Load environment variables
load_dotenv("key.env")

# Initialize OpenAI client
openai_client = openai.OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

# Beyond Presence API configuration
BEYOND_PRESENCE_API_KEY = os.getenv("BEYOND_PRESENCE_API_KEY")
BEYOND_PRESENCE_BASE_URL = "https://api.bey.dev/v1"

# Initialize FastAPI app
app = FastAPI(title="Hybrid Audio/Video Harassment Report Assistant")

# Mount static files
app.mount("/static", StaticFiles(directory="static"), name="static")

# Initialize templates
templates = Jinja2Templates(directory="templates")

# In-memory storage for conversations
CONVERSATIONS: Dict[str, Dict[str, Any]] = {}

# Pydantic models
class StartRequest(BaseModel):
    user_id: str

class MessageRequest(BaseModel):
    conversation_id: str
    text: str

def call_openai_with_fallback(messages: list, temperature: float = 0.7) -> str:
    """Call OpenAI API with fallback for rate limits"""
    try:
        response = openai_client.chat.completions.create(
            model="gpt-3.5-turbo-16k",
            messages=messages,
            temperature=temperature,
            max_tokens=500
        )
        return response.choices[0].message.content
    except Exception as e:
        print(f"OpenAI API Error: {e}")
        return "I understand you want to proceed. Let me help you with that information."

def get_beyond_presence_avatars() -> List[Dict[str, str]]:
    """Get available avatars from Beyond Presence"""
    try:
        response = requests.get(
            f"{BEYOND_PRESENCE_BASE_URL}/avatar",
            headers={
                "Content-Type": "application/json",
                "x-api-key": BEYOND_PRESENCE_API_KEY
            }
        )
        
        if response.status_code == 200:
            data = response.json()
            return data.get("data", [])
        else:
            print(f"Error getting avatars: {response.status_code}")
            return []
    except Exception as e:
        print(f"Beyond Presence API Error: {e}")
        return []

def generate_hybrid_audio_video(text: str, conversation_id: str) -> Dict[str, str]:
    """Generate hybrid audio/video using Beyond Presence avatars + Web Speech API"""
    try:
        # Get available avatars
        avatars = get_beyond_presence_avatars()
        
        if avatars:
            # Use the first available avatar
            selected_avatar = avatars[0]
            avatar_info = {
                "id": selected_avatar.get("id"),
                "name": selected_avatar.get("name"),
                "status": selected_avatar.get("status")
            }
        else:
            # Fallback to default avatar
            avatar_info = {
                "id": "fallback",
                "name": "AI Assistant",
                "status": "available"
            }
        
        return {
            "audio_url": None,  # Will use Web Speech API
            "video_url": None,  # Will use CSS animations with avatar info
            "avatar_id": avatar_info["id"],
            "avatar_name": avatar_info["name"],
            "avatar_status": avatar_info["status"],
            "text_for_speech": text,  # Text to be spoken by browser
            "error": None
        }
    except Exception as e:
        print(f"Hybrid audio/video error: {e}")
        return {
            "audio_url": None,
            "video_url": None,
            "avatar_id": "fallback",
            "avatar_name": "AI Assistant",
            "text_for_speech": text,
            "error": str(e)
        }

@app.get("/", response_class=HTMLResponse)
async def root(request: Request):
    """Main web interface with hybrid audio/video support"""
    return templates.TemplateResponse("index_hybrid.html", {"request": request})

@app.post("/api/start")
async def start_conversation(request: StartRequest):
    """Start a new conversation"""
    conversation_id = str(uuid.uuid4())
    
    # Initialize conversation in memory
    CONVERSATIONS[conversation_id] = {
        "conversation_id": conversation_id,
        "user_id": request.user_id,
        "messages": [],
        "collected_info": {},
        "created_at": datetime.now(timezone.utc).isoformat()
    }
    
    # Simple greeting
    greeting = "Hello! I'm here to help you file a harassment report. Please tell me your name and what happened."
    
    # Generate hybrid audio/video for greeting
    av_response = generate_hybrid_audio_video(greeting, conversation_id)
    
    # Store initial message
    CONVERSATIONS[conversation_id]["messages"].append({
        "role": "assistant",
        "content": greeting,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "text_for_speech": av_response.get("text_for_speech"),
        "avatar_id": av_response.get("avatar_id"),
        "avatar_name": av_response.get("avatar_name")
    })
    
    return {
        "conversation_id": conversation_id,
        "assistant_message": greeting,
        "status": "active",
        "text_for_speech": av_response.get("text_for_speech"),
        "avatar_id": av_response.get("avatar_id"),
        "avatar_name": av_response.get("avatar_name"),
        "avatar_status": av_response.get("avatar_status"),
        "error": av_response.get("error")
    }

@app.post("/api/message")
async def process_message(request: MessageRequest):
    """Process user message with hybrid audio/video output"""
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
        
        # Step 1: Only detect explicit report generation requests
        report_requested = any(phrase in request.text.lower() for phrase in [
            "i want the report", "generate the report", "create the report", "report now",
            "generate it now", "create it now", "i'm ready for the report", 
            "let's generate the report", "yes, generate the report", "yes, create the report",
            "generate the email", "create the email", "send the report", "final report",
            "i want the final report", "generate the final report", "create the final report"
        ])
        print(f"DEBUG: Report request detected: {report_requested}")
        
        # Step 2: If YES, generate HR email with all memory
        if report_requested:
            print("DEBUG: Generating HR email immediately")
            # Get all conversation history
            conversation_text = ""
            for msg in conversation["messages"]:
                role = "User" if msg["role"] == "user" else "Ana"
                conversation_text += f"{role}: {msg['content']}\n"
            
            # Generate HR email
            hr_email_prompt = f"""
You are creating a professional HR email report for a harassment incident. Based on the following conversation, create a comprehensive email that includes:

1. SUBJECT LINE: Clear, professional subject line
2. REPORTER INFORMATION: Name, email, department (if mentioned)
3. INCIDENT DETAILS: What happened, when, where, who was involved
4. HARASSMENT TYPE: Specific type of harassment (sexual, verbal, etc.)
5. WITNESSES: Any witnesses mentioned
6. IMPACT: Effects on the reporter
7. REQUESTED ACTION: What the reporter wants HR to do
8. URGENCY: If this is urgent or time-sensitive

CONVERSATION:
{conversation_text}

Create a professional, comprehensive HR email that captures ALL the important information shared during this conversation. Make it clear, detailed, and actionable for HR. Format it as a proper email with subject line and body.
"""
            
            try:
                hr_email_messages = [{"role": "user", "content": hr_email_prompt}]
                hr_email_response = call_openai_with_fallback(hr_email_messages, temperature=0.3)
                ai_response = f"I understand you want the report now. I have generated a comprehensive HR email with all the information we have gathered. Here is your report:\n\n{hr_email_response}"
            except Exception as e:
                ai_response = f"I understand you want the report now. I have gathered the following information for your HR report:\n\n{json.dumps(conversation.get('collected_info', {}), indent=2)}"
            
            # Generate hybrid audio/video for the response
            av_response = generate_hybrid_audio_video(ai_response, request.conversation_id)
            
            # Skip all other processing and return immediately
            conversation["messages"].append({
                "role": "assistant",
                "content": ai_response,
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "text_for_speech": av_response.get("text_for_speech"),
                "avatar_id": av_response.get("avatar_id"),
                "avatar_name": av_response.get("avatar_name")
            })
            
            return {
                "conversation_id": request.conversation_id,
                "assistant_message": ai_response,
                "status": "active",
                "collected_info": conversation.get("collected_info", {}),
                "text_for_speech": av_response.get("text_for_speech"),
                "avatar_id": av_response.get("avatar_id"),
                "avatar_name": av_response.get("avatar_name"),
                "avatar_status": av_response.get("avatar_status"),
                "error": av_response.get("error")
            }
        
        # Step 3: If NO, transcribe user response into key words and ask next question
        else:
            # Get all memory
            conversation_text = ""
            for msg in conversation["messages"]:
                role = "User" if msg["role"] == "user" else "Ana"
                conversation_text += f"{role}: {msg['content']}\n"
            
            # Simple regex-based information extraction
            collected_info = conversation.get("collected_info", {})
            text_lower = request.text.lower()
            
            # Extract name
            if not collected_info.get("name"):
                name_patterns = [
                    r"my name is ([A-Za-z\s]+?)(?:\s+and|\s+email|\s+want|\s+report|$)",
                    r"i'm ([A-Za-z\s]+?)(?:\s+and|\s+email|\s+want|\s+report|$)",
                    r"i am ([A-Za-z\s]+?)(?:\s+and|\s+email|\s+want|\s+report|$)",
                    r"name is ([A-Za-z\s]+?)(?:\s+and|\s+email|\s+want|\s+report|$)"
                ]
                for pattern in name_patterns:
                    match = re.search(pattern, request.text, re.IGNORECASE)
                    if match:
                        collected_info["name"] = match.group(1).strip()
                        break
            
            # Extract email
            if not collected_info.get("email"):
                email_patterns = [
                    r"([a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,})",
                    r"email is ([a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,})",
                    r"my email is ([a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,})"
                ]
                for pattern in email_patterns:
                    match = re.search(pattern, request.text, re.IGNORECASE)
                    if match:
                        collected_info["email"] = match.group(1).strip()
                        break
            
            # Extract incident details
            if not collected_info.get("incident"):
                if any(word in text_lower for word in ["harassment", "inappropriate", "incident", "happened", "problem", "comments", "said", "made", "supervisor", "manager", "boss"]):
                    collected_info["incident"] = "reported"
            
            # Extract harasser name
            if not collected_info.get("harasser"):
                harasser_patterns = [
                    r"([A-Za-z\s]+) made",
                    r"([A-Za-z\s]+) said",
                    r"supervisor ([A-Za-z\s]+)",
                    r"manager ([A-Za-z\s]+)",
                    r"([A-Za-z\s]+) harassed"
                ]
                for pattern in harasser_patterns:
                    match = re.search(pattern, request.text, re.IGNORECASE)
                    if match:
                        collected_info["harasser"] = match.group(1).strip()
                        break
            
            # Extract witnesses
            if not collected_info.get("witnesses"):
                if any(word in text_lower for word in ["witnesses", "witnessed", "saw", "present", "colleagues", "coworkers", "people"]):
                    collected_info["witnesses"] = "mentioned"
            
            # Extract location
            if not collected_info.get("location"):
                location_patterns = [
                    r"in ([A-Za-z\s]+)",
                    r"at ([A-Za-z\s]+)",
                    r"location ([A-Za-z\s]+)",
                    r"([A-Za-z\s]+) room",
                    r"([A-Za-z\s]+) office"
                ]
                for pattern in location_patterns:
                    match = re.search(pattern, request.text, re.IGNORECASE)
                    if match:
                        collected_info["location"] = match.group(1).strip()
                        break
            
            # Update collected info
            conversation["collected_info"] = collected_info
            
            # Generate next question using simple logic
            current_info = conversation.get("collected_info", {})
            
            if not current_info.get("name"):
                ai_response = "Thank you for sharing that information. Could you please tell me your name?"
            elif not current_info.get("email"):
                ai_response = "Thank you for that information. Could you please provide your email address?"
            elif not current_info.get("incident"):
                ai_response = "I understand. Could you please tell me more about what happened?"
            elif not current_info.get("harasser"):
                ai_response = "Thank you for sharing that. Could you please tell me who was involved in this incident?"
            elif not current_info.get("witnesses"):
                ai_response = "I appreciate you sharing that information. Were there any witnesses to this incident?"
            elif not current_info.get("location"):
                ai_response = "Thank you for that information. Could you please tell me where this incident occurred?"
            else:
                ai_response = "Thank you for providing all that information. I have everything I need to generate your report. Would you like me to create the final report now?"
        
            # Generate hybrid audio/video for the response
            av_response = generate_hybrid_audio_video(ai_response, request.conversation_id)
        
        # Store AI response
        conversation["messages"].append({
            "role": "assistant",
            "content": ai_response,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "text_for_speech": av_response.get("text_for_speech"),
            "avatar_id": av_response.get("avatar_id"),
            "avatar_name": av_response.get("avatar_name")
        })
        
        return {
            "conversation_id": request.conversation_id,
            "assistant_message": ai_response,
            "status": "active",
            "collected_info": conversation.get("collected_info", {}),
            "text_for_speech": av_response.get("text_for_speech"),
            "avatar_id": av_response.get("avatar_id"),
            "avatar_name": av_response.get("avatar_name"),
            "avatar_status": av_response.get("avatar_status"),
            "error": av_response.get("error")
        }
        
    except Exception as e:
        print(f"Error: {e}")
        raise HTTPException(status_code=500, detail=f"Error: {str(e)}")

@app.get("/api/conversation/{conversation_id}/report")
async def generate_report(conversation_id: str):
    """Generate comprehensive HR email report with hybrid audio/video"""
    conversation = CONVERSATIONS.get(conversation_id)
    if not conversation:
        raise HTTPException(status_code=404, detail="Conversation not found")

    # Create comprehensive conversation text
    conversation_text = ""
    for msg in conversation["messages"]:
        role = "User" if msg["role"] == "user" else "Ana"
        conversation_text += f"{role}: {msg['content']}\n"

    # Generate comprehensive HR email
    hr_email_prompt = f"""
You are creating a professional HR email report for a harassment incident. Based on the following conversation, create a comprehensive email that includes:

1. SUBJECT LINE: Clear, professional subject line
2. REPORTER INFORMATION: Name, email, department (if mentioned)
3. INCIDENT DETAILS: What happened, when, where, who was involved
4. HARASSMENT TYPE: Specific type of harassment (sexual, verbal, etc.)
5. WITNESSES: Any witnesses mentioned
6. IMPACT: Effects on the reporter
7. REQUESTED ACTION: What the reporter wants HR to do
8. URGENCY: If this is urgent or time-sensitive

CONVERSATION:
{conversation_text}

COLLECTED INFORMATION:
{json.dumps(conversation["collected_info"], indent=2)}

Create a professional, comprehensive HR email that captures ALL the important information shared during this conversation. Make it clear, detailed, and actionable for HR. Format it as a proper email with subject line and body.
"""

    try:
        hr_email_messages = [{"role": "user", "content": hr_email_prompt}]
        hr_email_response = call_openai_with_fallback(hr_email_messages, temperature=0.3)
    except Exception as e:
        hr_email_response = "Unable to generate HR email. Please refer to the conversation details below."

    # Generate hybrid audio/video for the report summary
    report_summary = f"Your HR report has been generated. Here are the key details: {hr_email_response[:200]}..."
    av_response = generate_hybrid_audio_video(report_summary, conversation_id)

    return {
        "report_id": str(uuid.uuid4()),
        "conversation_id": conversation_id,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "collected_information": conversation["collected_info"],
        "conversation_summary": conversation["messages"],
        "hr_email": hr_email_response,
        "report_status": "Generated comprehensive HR email with all gathered information",
        "text_for_speech": av_response.get("text_for_speech"),
        "avatar_id": av_response.get("avatar_id"),
        "avatar_name": av_response.get("avatar_name"),
        "avatar_status": av_response.get("avatar_status"),
        "error": av_response.get("error")
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8010)
