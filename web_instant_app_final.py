#!/usr/bin/env python3
"""
Final simplified implementation following the user's specification:
1. For each user response, check if user requested a report (simple keyword matching)
2. If YES: Send all memory to OpenAI and ask it to summarize into HR email
3. If NO: Send all memory to OpenAI to transcribe user response into key words, then ask for next question
"""

import os
import json
import re
import uuid
import time
from datetime import datetime, timezone
from typing import Dict, Any, List
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import HTMLResponse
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
app = FastAPI(title="Harassment Report Assistant")

# Mount static files
app.mount("/static", StaticFiles(directory="static"), name="static")

# Initialize templates
templates = Jinja2Templates(directory="templates")

# In-memory storage for conversations
CONVERSATIONS: Dict[str, Dict[str, Any]] = {}

# Simple rate limiting
last_api_call = 0

# Pydantic models
class StartRequest(BaseModel):
    user_id: str

class MessageRequest(BaseModel):
    conversation_id: str
    text: str

def call_openai(messages: list, temperature: float = 0.7) -> str:
    """Call OpenAI API with rate limiting"""
    global last_api_call
    
    # Simple rate limiting - wait at least 5 seconds between calls
    current_time = time.time()
    if current_time - last_api_call < 5:
        wait_time = 5 - (current_time - last_api_call)
        print(f"Rate limiting: waiting {wait_time:.1f} seconds...")
        time.sleep(wait_time)
    
    try:
        last_api_call = time.time()
        response = openai_client.chat.completions.create(
            model="gpt-3.5-turbo-16k",
            messages=messages,
            temperature=temperature,
            max_tokens=500
        )
        return response.choices[0].message.content
    except Exception as e:
        print(f"OpenAI API Error: {e}")
        return "I apologize, but I'm having trouble processing your message right now. Please try again."

@app.get("/", response_class=HTMLResponse)
async def root(request: Request):
    """Main web interface"""
    return templates.TemplateResponse("index.html", {"request": request})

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

@app.post("/api/message")
async def process_message(request: MessageRequest):
    """Process user message following the new specification"""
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
        
        # Step 1: Simple keyword matching to detect report request
        report_requested = any(phrase in request.text.lower() for phrase in [
            "i want the report", "generate the report", "create the report", "report now",
            "generate it", "create it", "i'm ready", "let's do it", "yes",
            "now", "immediately", "right away", "want", "need", "ready", "done", "finish", "stop"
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
                hr_email_response = call_openai(hr_email_messages, temperature=0.3)
                ai_response = f"I understand you want the report now. I have generated a comprehensive HR email with all the information we have gathered. Here is your report:\n\n{hr_email_response}"
            except Exception as e:
                ai_response = f"I understand you want the report now. I have gathered the following information for your HR report:\n\n{json.dumps(conversation.get('collected_info', {}), indent=2)}"
            
            # Skip all other processing and return immediately
            conversation["messages"].append({
                "role": "assistant",
                "content": ai_response,
                "timestamp": datetime.now(timezone.utc).isoformat()
            })
            
            return {
                "conversation_id": request.conversation_id,
                "assistant_message": ai_response,
                "status": "active",
                "collected_info": conversation.get("collected_info", {})
            }
        
        # Step 3: If NO, transcribe user response into key words and ask next question
        else:
            # Get all memory
            conversation_text = ""
            for msg in conversation["messages"]:
                role = "User" if msg["role"] == "user" else "Ana"
                conversation_text += f"{role}: {msg['content']}\n"
            
            # Transcribe user response into key words
            transcription_prompt = f"""
You are transcribing a user's response about a harassment incident into key information that should be stored in memory.

CONVERSATION HISTORY:
{conversation_text}

USER'S LAST RESPONSE: "{request.text}"

Extract and transcribe the following information from the user's last response:
- Name (if mentioned)
- Email (if mentioned)
- Department (if mentioned)
- Incident details (what happened, when, where, who was involved)
- Harasser name (if mentioned)
- Witnesses (if mentioned)
- Location (if mentioned)
- Any other relevant details

Respond with a JSON object containing only the new information extracted from the user's last response. If no new information is provided, respond with an empty JSON object {{}}.

Example format:
{{
    "name": "John Smith",
    "email": "john@example.com",
    "incident": "inappropriate comments about appearance",
    "harasser": "Sarah",
    "witnesses": "colleagues present",
    "location": "conference room"
}}
"""
            
            try:
                transcription_messages = [{"role": "user", "content": transcription_prompt}]
                transcription_response = call_openai(transcription_messages, temperature=0.1)
                
                # Parse the transcription response
                try:
                    new_info = json.loads(transcription_response)
                    # Update collected info with new information
                    current_info = conversation.get("collected_info", {})
                    for key, value in new_info.items():
                        if value and value.strip():
                            current_info[key] = value.strip()
                    conversation["collected_info"] = current_info
                except json.JSONDecodeError:
                    print(f"Error parsing transcription: {transcription_response}")
            except Exception as e:
                print(f"Error transcribing user response: {e}")
            
            # Generate next question
            next_question_prompt = f"""
You are Ana, an empathetic AI assistant helping someone file a harassment report.

CONVERSATION HISTORY:
{conversation_text}

CURRENTLY COLLECTED INFORMATION:
{json.dumps(conversation.get("collected_info", {}), indent=2)}

Based on the conversation and collected information, ask ONE relevant question to gather more information needed for a harassment report. 

Guidelines:
- Be empathetic and supportive
- Ask for information that hasn't been collected yet
- Don't ask for information that's already been provided
- Keep the question short and clear
- Focus on essential information: name, email, incident details, harasser, witnesses, location
- If you have enough information, ask if they want to generate the report

Respond with only the question - no other text.
"""
            
            try:
                next_question_messages = [{"role": "user", "content": next_question_prompt}]
                ai_response = call_openai(next_question_messages, temperature=0.7)
            except Exception as e:
                ai_response = "Thank you for sharing that information. Could you please tell me more about what happened?"
        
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
            "collected_info": conversation.get("collected_info", {})
        }
        
    except Exception as e:
        print(f"Error: {e}")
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
        hr_email_response = call_openai(hr_email_messages, temperature=0.3)
    except Exception as e:
        hr_email_response = "Unable to generate HR email. Please refer to the conversation details below."

    return {
        "report_id": str(uuid.uuid4()),
        "conversation_id": conversation_id,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "collected_information": conversation["collected_info"],
        "conversation_summary": conversation["messages"],
        "hr_email": hr_email_response,
        "report_status": "Generated comprehensive HR email with all gathered information"
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8006)
