#!/usr/bin/env python3
"""
Beyond Presence Speech Bridge - Speech Recognition + Communication Intermediary
Beyond Presence transcribes user speech to text input and speaks HR responses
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

# Initialize FastAPI app
app = FastAPI(title="Beyond Presence Speech Bridge - Speech Recognition + HR Assistant")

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

class SpeechTranscription(BaseModel):
    conversation_id: str
    transcribed_text: str
    confidence: float
    timestamp: str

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

def create_speech_bridge_communication(user_input: str, hr_response: str, conversation_id: str) -> Dict[str, str]:
    """Create speech bridge communication data for Beyond Presence with TTS"""
    return {
        "type": "speech_bridge_communication",
        "user_input": user_input,
        "hr_response": hr_response,
        "conversation_id": conversation_id,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "beyond_presence_url": "https://bey.chat/a1a9da9f-948f-4328-ad6b-0c3ce8c529a7",
        "role": "speech_bridge",  # Beyond Presence handles speech input and output
        "beyond_presence_tts": {
            "enabled": True,
            "text_to_speak": hr_response,
            "voice_settings": {
                "voice": "natural",
                "speed": 1.0,
                "pitch": 1.0
            }
        }
    }

@app.get("/", response_class=HTMLResponse)
async def root(request: Request):
    """Main web interface with Beyond Presence speech bridge"""
    return templates.TemplateResponse("index_speech_bridge.html", {"request": request})

@app.post("/api/start")
async def start_conversation(request: StartRequest):
    """Start a new conversation with HR assistant"""
    conversation_id = str(uuid.uuid4())
    
    # Initialize conversation in memory
    CONVERSATIONS[conversation_id] = {
        "conversation_id": conversation_id,
        "user_id": request.user_id,
        "messages": [],
        "collected_info": {},
        "created_at": datetime.now(timezone.utc).isoformat()
    }
    
    # Initial greeting from HR assistant
    hr_greeting = "Hello! I'm here to help you file a harassment report. Please tell me your name and what happened."
    
    # Create speech bridge communication data
    bridge_data = create_speech_bridge_communication("", hr_greeting, conversation_id)
    
    # Store initial message
    CONVERSATIONS[conversation_id]["messages"].append({
        "role": "assistant",
        "content": hr_greeting,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "bridge_data": bridge_data
    })
    
    return {
        "conversation_id": conversation_id,
        "hr_assistant_message": hr_greeting,
        "status": "active",
        "bridge_data": bridge_data
    }

@app.post("/api/message")
async def process_message(request: MessageRequest):
    """Process user message through Beyond Presence speech bridge to HR assistant"""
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
        
        print(f"SPEECH BRIDGE: User said: '{request.text}'")
        
        # Initialize bridge_data
        bridge_data = None
        
        # Step 1: Check if user wants report generation
        report_requested = any(phrase in request.text.lower() for phrase in [
            "i want the report", "generate the report", "create the report", "report now",
            "generate it now", "create it now", "i'm ready for the report", 
            "let's generate the report", "yes, generate the report", "yes, create the report",
            "generate the email", "create the email", "send the report", "final report",
            "i want the final report", "generate the final report", "create the final report"
        ])
        
        # Step 2: If YES, generate HR email immediately
        if report_requested:
            print("SPEECH BRIDGE: User requested report - generating HR email")
            # Get all conversation history
            conversation_text = ""
            for msg in conversation["messages"]:
                role = "User" if msg["role"] == "user" else "HR Assistant"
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
                hr_response = f"I understand you want the report now. I have generated a comprehensive HR email with all the information we have gathered. Here is your report:\n\n{hr_email_response}"
            except Exception as e:
                hr_response = f"I understand you want the report now. I have gathered the following information for your HR report:\n\n{json.dumps(conversation.get('collected_info', {}), indent=2)}"
            
            # Create speech bridge communication data
            bridge_data = create_speech_bridge_communication(request.text, hr_response, request.conversation_id)
            
            # Store HR assistant response
            conversation["messages"].append({
                "role": "assistant",
                "content": hr_response,
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "bridge_data": bridge_data
            })
            
            print(f"SPEECH BRIDGE: HR Assistant responded: '{hr_response[:100]}...'")
            
            return {
                "conversation_id": request.conversation_id,
                "hr_assistant_message": hr_response,
                "status": "active",
                "collected_info": conversation.get("collected_info", {}),
                "bridge_data": bridge_data
            }
        
        # Step 3: If NO, process through HR assistant logic
        else:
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
            
            # Generate HR assistant response using simple logic
            current_info = conversation.get("collected_info", {})
            
            if not current_info.get("name"):
                hr_response = "Thank you for sharing that information. Could you please tell me your name?"
            elif not current_info.get("email"):
                hr_response = "Thank you for that information. Could you please provide your email address?"
            elif not current_info.get("incident"):
                hr_response = "I understand. Could you please tell me more about what happened?"
            elif not current_info.get("harasser"):
                hr_response = "Thank you for sharing that. Could you please tell me who was involved in this incident?"
            elif not current_info.get("witnesses"):
                hr_response = "I appreciate you sharing that information. Were there any witnesses to this incident?"
            elif not current_info.get("location"):
                hr_response = "Thank you for that information. Could you please tell me where this incident occurred?"
            else:
                hr_response = "Thank you for providing all that information. I have everything I need to generate your report. Would you like me to create the final report now?"
        
            # Create speech bridge communication data
            bridge_data = create_speech_bridge_communication(request.text, hr_response, request.conversation_id)
        
        # Ensure bridge_data is always defined
        if bridge_data is None:
            bridge_data = create_speech_bridge_communication(request.text, hr_response, request.conversation_id)
        
        # Store HR assistant response
        conversation["messages"].append({
            "role": "assistant",
            "content": hr_response,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "bridge_data": bridge_data
        })
        
        print(f"SPEECH BRIDGE: HR Assistant responded: '{hr_response}'")
        
        return {
            "conversation_id": request.conversation_id,
            "hr_assistant_message": hr_response,
            "status": "active",
            "collected_info": conversation.get("collected_info", {}),
            "bridge_data": bridge_data
        }
        
    except Exception as e:
        print(f"Error: {e}")
        raise HTTPException(status_code=500, detail=f"Error: {str(e)}")

@app.post("/api/speech/transcription")
async def log_speech_transcription(request: SpeechTranscription):
    """Log speech transcription from Beyond Presence"""
    try:
        conversation = CONVERSATIONS.get(request.conversation_id)
        if not conversation:
            raise HTTPException(status_code=404, detail="Conversation not found")
        
        # Log the speech transcription
        print(f"SPEECH TRANSCRIPTION:")
        print(f"  Transcribed text: {request.transcribed_text}")
        print(f"  Confidence: {request.confidence}")
        
        # Store the speech transcription
        conversation["speech_transcription"] = {
            "transcribed_text": request.transcribed_text,
            "confidence": request.confidence,
            "timestamp": request.timestamp
        }
        
        return {
            "status": "success",
            "message": "Speech transcription logged successfully",
            "conversation_id": request.conversation_id
        }
        
    except Exception as e:
        print(f"Error logging speech transcription: {e}")
        raise HTTPException(status_code=500, detail=f"Error: {str(e)}")

@app.get("/api/conversation/{conversation_id}/report")
async def generate_report(conversation_id: str):
    """Generate comprehensive HR email report"""
    conversation = CONVERSATIONS.get(conversation_id)
    if not conversation:
        raise HTTPException(status_code=404, detail="Conversation not found")

    # Create comprehensive conversation text
    conversation_text = ""
    for msg in conversation["messages"]:
        role = "User" if msg["role"] == "user" else "HR Assistant"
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

    # Include speech transcription data
    speech_data = conversation.get("speech_transcription", {})

    return {
        "report_id": str(uuid.uuid4()),
        "conversation_id": conversation_id,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "collected_information": conversation["collected_info"],
        "conversation_summary": conversation["messages"],
        "hr_email": hr_email_response,
        "report_status": "Generated comprehensive HR email with all gathered information",
        "speech_transcription": speech_data,
        "beyond_presence_url": "https://bey.chat/a1a9da9f-948f-4328-ad6b-0c3ce8c529a7"
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8014)
