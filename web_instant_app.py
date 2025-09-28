#!/usr/bin/env python3
"""
Web Instant AI Harassment Reporting System
- Full web interface
- AI-powered responses
- Fast and simple
"""

from fastapi import FastAPI, HTTPException, Request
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
from typing import Dict, Any

# Load environment variables
load_dotenv("key.env")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
if not OPENAI_API_KEY:
    raise RuntimeError("OPENAI_API_KEY missing in key.env")

# Initialize OpenAI client
openai_client = OpenAI(api_key=OPENAI_API_KEY)

# Initialize FastAPI app
app = FastAPI(title="Web Instant AI Harassment Reporting System", version="1.0.0")

# Mount static files
app.mount("/static", StaticFiles(directory="static"), name="static")

# Templates
templates = Jinja2Templates(directory="templates")

# Global memory
CONVERSATIONS: Dict[str, Dict[str, Any]] = {}

class MessageRequest(BaseModel):
    conversation_id: str
    text: str

class StartRequest(BaseModel):
    user_id: str = "user"

def call_openai(messages: list, temperature: float = 0.7) -> str:
    """Call OpenAI API - fast"""
    try:
        response = openai_client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=messages,
            temperature=temperature,
            max_tokens=500
        )
        return response.choices[0].message.content
    except Exception as e:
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
    """Process user message"""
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
        
        # Build conversation context
        conversation_history = []
        for msg in conversation["messages"][-6:]:  # Last 6 messages
            conversation_history.append(f"{msg['role']}: {msg['content']}")
        
        # Get current collected info for context
        current_info = conversation.get("collected_info", {})
        
        # Determine what information is still needed
        needed_info = []
        if not current_info.get("name"):
            needed_info.append("name")
        if not current_info.get("email"):
            needed_info.append("email")
        if not current_info.get("incident"):
            needed_info.append("incident details")
        if not current_info.get("harasser"):
            needed_info.append("harasser name")
        if not current_info.get("witnesses"):
            needed_info.append("witnesses")
        if not current_info.get("location"):
            needed_info.append("location")
        
        # Check if we have enough information for a report
        essential_info = ["name", "email", "incident"]
        has_essential = all(current_info.get(field) for field in essential_info)
        has_sufficient_info = has_essential and len(current_info) >= 3
        
        # Consider incident information complete if it contains any incident-related words
        incident_complete = current_info.get("incident") and any(word in str(current_info.get("incident", "")).lower() for word in ["reported", "detailed", "harassment", "inappropriate", "comments", "incident"])
        
        # Also check if the user has mentioned any incident-related words in their messages
        if not incident_complete:
            recent_messages = conversation.get("messages", [])[-3:]  # Last 3 messages
            for msg in recent_messages:
                if msg.get("role") == "user":
                    user_text = msg.get("content", "").lower()
                    if any(word in user_text for word in ["harassment", "inappropriate", "comments", "said", "made", "supervisor", "manager", "boss", "incident", "happened"]):
                        incident_complete = True
                        break
        
        # Count how many messages we've had - if we have essential info and 3+ messages, suggest report
        message_count = len(conversation.get("messages", []))
        should_suggest_report = has_essential and (message_count >= 3 or len(current_info) >= 3)
        
        # If we have essential info and the AI has been asking for the same thing, force report suggestion
        last_ai_message = conversation.get("messages", [])[-1]["content"].lower() if conversation.get("messages") else ""
        asking_for_same_thing = any(phrase in last_ai_message for phrase in ["date", "time", "when", "location", "where"])
        force_report = has_essential and asking_for_same_thing and message_count >= 3
        
        # Check if user is requesting report generation - be more aggressive
        user_requesting_report = any(phrase in request.text.lower() for phrase in [
            "generate report", "create report", "final report", "i want the report", 
            "make the report", "give me the report", "report now", "create it",
            "generate it", "make it", "i'm ready", "let's do it", "yes",
            "report", "generate", "create", "now", "immediately", "right away",
            "want", "need", "ready", "done", "finish", "stop", "quickly", "fast"
        ])
        
        # Also check if user is expressing urgency or wanting to proceed
        if not user_requesting_report:
            user_requesting_report = any(phrase in request.text.lower() for phrase in [
                "proceed", "continue", "go ahead", "start", "begin", "move forward"
            ])
        
        # Check if user is expressing frustration or urgency
        if not user_requesting_report:
            user_requesting_report = any(phrase in request.text.lower() for phrase in [
                "enough", "stop asking", "no more", "that's all", "all i have"
            ])
        
        # AI prompt with strict memory awareness
        prompt = f"""
You are Ana, an empathetic AI assistant helping someone file a harassment report.

CONVERSATION HISTORY:
{chr(10).join(conversation_history)}

ALREADY COLLECTED INFORMATION (NEVER ASK FOR THESE AGAIN):
{json.dumps(current_info, indent=2)}

STILL NEEDED INFORMATION: {needed_info if needed_info else "NONE - ALL INFORMATION COLLECTED"}

SUFFICIENT INFO FOR REPORT: {"YES" if has_sufficient_info else "NO"}
SHOULD SUGGEST REPORT: {"YES" if should_suggest_report else "NO"}
FORCE REPORT: {"YES" if force_report else "NO"}
USER REQUESTING REPORT: {"YES" if user_requesting_report else "NO"}
INCIDENT COMPLETE: {"YES" if incident_complete else "NO"}

IMPORTANT: Before asking any question, check the conversation history above to see if you've already asked it. If you've already asked about witnesses, location, date, time, or any other information, DO NOT ask again.

CRITICAL RULES:
1. NEVER ask for information that's already in the "ALREADY COLLECTED INFORMATION" above
2. ONLY ask for information from the "STILL NEEDED INFORMATION" list
3. If "USER REQUESTING REPORT" is YES, STOP asking questions immediately and acknowledge their request - DO NOT ask for more details
4. If "FORCE REPORT" is YES, ask if they want to generate the final report
5. If "SHOULD SUGGEST REPORT" is YES, ask if they want to generate the final report
6. If "SUFFICIENT INFO FOR REPORT" is YES, ask if they want to generate the final report
7. If "STILL NEEDED INFORMATION" is empty, ask if they want to generate the final report
8. Be empathetic and supportive
9. Keep responses short and clear
10. ALWAYS respect user requests for report generation, even if some details are missing
11. If "INCIDENT COMPLETE" is YES, DO NOT ask for more incident details
12. If incident information contains "detailed" or "reported", consider it sufficient - DO NOT ask for more incident details
13. If the user has provided any description of harassment, inappropriate behavior, or incidents, consider incident information complete
14. If the user mentions "inappropriate comments", "harassment", "sexual harassment", or any incident description, consider incident details sufficient
15. DO NOT ask for "specific comments" or "more details" if incident information is already collected
16. NEVER ask the same question twice - check the conversation history before asking
17. If you've already asked about witnesses, location, or any other information, DO NOT ask again
18. Always check what information is already collected before asking any questions
19. MOST IMPORTANT: If user says "report", "generate", "create", "now", "immediately", or "right away", STOP asking questions and prepare for report generation

RESPOND naturally, but NEVER repeat questions for already collected information.
"""

        # AI call
        messages = [{"role": "user", "content": prompt}]
        ai_response = call_openai(messages, temperature=0.7)
        
        # Check if AI is asking for already collected information and provide fallback
        ai_response_lower = ai_response.lower()
        asking_for_duplicate = False
        
        # More comprehensive patterns to detect actual questions for already collected info
        if current_info.get("name") and any(phrase in ai_response_lower for phrase in ["what's your name", "tell me your name", "who are you", "can you tell me your name", "what is your name", "your name"]):
            asking_for_duplicate = True
        if current_info.get("email") and any(phrase in ai_response_lower for phrase in ["what's your email", "tell me your email", "can you provide your email", "what is your email address", "your email", "email address"]):
            asking_for_duplicate = True
        if incident_complete and any(phrase in ai_response_lower for phrase in ["what happened", "tell me what happened", "can you tell me what happened", "what was the incident", "describe the incident", "tell me about the incident", "what specifically happened", "details about what happened", "more details about what happened", "specific comments", "what did", "what exactly", "comments made", "what was said", "describe", "details", "specific"]):
            asking_for_duplicate = True
        if current_info.get("harasser") and any(phrase in ai_response_lower for phrase in ["who was the harasser", "who harassed you", "tell me who harassed you", "who made the comments", "who said", "who did", "harasser", "supervisor", "manager"]):
            asking_for_duplicate = True
        if current_info.get("witnesses") and any(phrase in ai_response_lower for phrase in ["were there witnesses", "who witnessed", "tell me about witnesses", "any witnesses", "witnesses", "witnessed", "saw", "present", "colleagues", "anyone else"]):
            asking_for_duplicate = True
        if current_info.get("location") and any(phrase in ai_response_lower for phrase in ["where did it happen", "what location", "tell me the location", "where was this", "location", "where", "place"]):
            asking_for_duplicate = True
        
        # Check if AI is asking for information that was already mentioned in conversation
        if any(phrase in ai_response_lower for phrase in ["company", "organization", "workplace", "employer"]):
            # Check if company was mentioned in conversation
            conversation_text = " ".join([msg["content"] for msg in conversation.get("messages", []) if msg["role"] == "user"])
            if any(word in conversation_text.lower() for word in ["company", "organization", "workplace", "employer", "abc", "corp", "inc", "llc"]):
                asking_for_duplicate = True
        
        # If AI is asking for already collected info, provide a rule-based response
        if asking_for_duplicate:
            if has_sufficient_info or user_requesting_report:
                ai_response = "Thank you for providing all the information. I have everything I need to generate your report. Would you like me to create the final report now?"
            elif not needed_info:
                ai_response = "Thank you for providing all the information. I have everything I need to generate your report. Would you like me to create the final report now?"
            else:
                # Only ask for the next needed piece of information
                next_question = f"Thank you for that information. Could you please tell me about {needed_info[0]}?"
                ai_response = next_question
        
        # Check if user explicitly wants a report
        user_wants_report = any(phrase in request.text.lower() for phrase in [
            "generate report", "create report", "final report", "i want the report", 
            "make the report", "give me the report", "report now", "create it",
            "generate it", "make it", "i'm ready", "let's do it", "yes"
        ])
        
        # Debug logging
        print(f"DEBUG: User text: {request.text}")
        print(f"DEBUG: User requesting report: {user_requesting_report}")
        
        # If user wants report, STOP asking questions and generate it immediately
        if user_requesting_report:
            # Generate comprehensive summary immediately
            conversation_text = ""
            for msg in conversation["messages"]:
                role = "User" if msg["role"] == "user" else "Ana"
                conversation_text += f"{role}: {msg['content']}\n"

            # Generate comprehensive HR email immediately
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
                ai_response = f"I understand you want the report now. I have generated a comprehensive HR email with all the information we have gathered. Here is your report:\n\n{hr_email_response}"
            except Exception as e:
                ai_response = "I understand you want the report now. I have gathered the following information for your HR report:\n\n" + json.dumps(conversation["collected_info"], indent=2)
            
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
                "collected_info": conversation["collected_info"]
            }
        
        # If we should force report or suggest report but AI didn't, force it
        elif (force_report or should_suggest_report) and not any(phrase in ai_response.lower() for phrase in ["report", "generate", "create", "final"]):
            ai_response = "Thank you for providing all the information. I have everything I need to generate your report. Would you like me to create the final report now?"
        
        # Store AI response
        conversation["messages"].append({
            "role": "assistant",
            "content": ai_response,
            "timestamp": datetime.now(timezone.utc).isoformat()
        })
        
        # Enhanced info extraction
        collected_info = conversation.get("collected_info", {})
        text_lower = request.text.lower()
        
        # Extract name (multiple patterns)
        if not collected_info.get("name"):
            import re
            name_patterns = [
                r"my name is ([A-Za-z\s]+)",
                r"i'm ([A-Za-z\s]+)",
                r"i am ([A-Za-z\s]+)",
                r"call me ([A-Za-z\s]+)"
            ]
            for pattern in name_patterns:
                name_match = re.search(pattern, request.text, re.IGNORECASE)
                if name_match:
                    collected_info["name"] = name_match.group(1).strip()
                    break
        
        # Extract email
        if not collected_info.get("email"):
            import re
            email_match = re.search(r"([a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,})", request.text)
            if email_match:
                collected_info["email"] = email_match.group(1)
        
        # Extract department/company
        if not collected_info.get("department"):
            if any(word in text_lower for word in ["work", "department", "company", "office", "job"]):
                # Try to extract the actual department/company name
                dept_patterns = [
                    r"work in ([A-Za-z\s]+)",
                    r"department of ([A-Za-z\s]+)",
                    r"at ([A-Za-z\s]+) company",
                    r"for ([A-Za-z\s]+)"
                ]
                for pattern in dept_patterns:
                    dept_match = re.search(pattern, request.text, re.IGNORECASE)
                    if dept_match:
                        collected_info["department"] = dept_match.group(1).strip()
                        break
                else:
                    collected_info["department"] = "mentioned"
        
        # Extract incident details
        if not collected_info.get("incident"):
            if any(word in text_lower for word in ["harassment", "inappropriate", "incident", "happened", "problem", "comments", "said", "made", "supervisor", "manager", "boss"]):
                # Try to extract more specific incident details
                incident_patterns = [
                    r"made (.+?) comments",
                    r"said (.+?) about",
                    r"harassment (.+?)",
                    r"inappropriate (.+?)",
                    r"(.+?) happened"
                ]
                for pattern in incident_patterns:
                    match = re.search(pattern, request.text, re.IGNORECASE)
                    if match:
                        collected_info["incident"] = match.group(1).strip()
                        break
                else:
                    # If we have any incident-related words, mark as detailed
                    collected_info["incident"] = "detailed - " + request.text[:100] + "..."
        
        # Also check if we already have incident info and update it with more details
        elif collected_info.get("incident") == "reported" and any(word in text_lower for word in ["harassment", "inappropriate", "comments", "said", "made"]):
            # Update with more specific details
            incident_patterns = [
                r"made (.+?) comments",
                r"said (.+?) about",
                r"harassment (.+?)",
                r"inappropriate (.+?)",
                r"(.+?) happened"
            ]
            for pattern in incident_patterns:
                match = re.search(pattern, request.text, re.IGNORECASE)
                if match:
                    collected_info["incident"] = match.group(1).strip()
                    break
            else:
                # Update with more context
                collected_info["incident"] = "detailed - " + request.text[:100] + "..."
        
        # Extract harasser name
        if not collected_info.get("harasser"):
            harasser_patterns = [
                r"([A-Za-z\s]+) made",
                r"([A-Za-z\s]+) said",
                r"supervisor ([A-Za-z\s]+)",
                r"manager ([A-Za-z\s]+)"
            ]
            for pattern in harasser_patterns:
                harasser_match = re.search(pattern, request.text, re.IGNORECASE)
                if harasser_match:
                    collected_info["harasser"] = harasser_match.group(1).strip()
                    break
        
        # Extract witnesses
        if not collected_info.get("witnesses"):
            if any(word in text_lower for word in ["witness", "saw", "present", "there", "colleagues"]):
                collected_info["witnesses"] = "mentioned"
        
        # Extract location
        if not collected_info.get("location"):
            if any(word in text_lower for word in ["room", "office", "conference", "meeting", "building"]):
                location_patterns = [
                    r"in the ([A-Za-z\s]+)",
                    r"at ([A-Za-z\s]+)",
                    r"([A-Za-z\s]+) room"
                ]
                for pattern in location_patterns:
                    location_match = re.search(pattern, request.text, re.IGNORECASE)
                    if location_match:
                        collected_info["location"] = location_match.group(1).strip()
                        break
        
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
    uvicorn.run(app, host="0.0.0.0", port=8005)
