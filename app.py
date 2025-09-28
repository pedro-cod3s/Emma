"""
AI-Powered Harassment Reporting System
A sophisticated conversational AI that helps users file harassment reports with empathy and safety features.
"""

import os
import json
import uuid
import asyncio
import logging
from datetime import datetime, timezone
from typing import Dict, Any, Optional, List, Tuple
from pathlib import Path

from fastapi import FastAPI, HTTPException, UploadFile, File, Form, Request
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse, FileResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel, Field
from openai import OpenAI
from dotenv import load_dotenv
# import speech_recognition as sr
# from pydub import AudioSegment
# import numpy as np
# Simple emotion analysis without external dependencies
# import nltk

from db.client import connect

# Load environment variables
load_dotenv("key.env")

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Configuration
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o")
FALLBACK_MODEL = "gpt-4o-mini"

if not OPENAI_API_KEY:
    logger.error("OPENAI_API_KEY missing in key.env")
    raise RuntimeError("OPENAI_API_KEY missing in key.env")

# Initialize OpenAI client
openai_client = OpenAI(api_key=OPENAI_API_KEY)

# Initialize FastAPI app
app = FastAPI(
    title="AI Harassment Reporting System",
    description="Empathetic AI assistant for filing harassment reports",
    version="2.1.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static files
app.mount("/static", StaticFiles(directory="static"), name="static")

# Setup templates
templates = Jinja2Templates(directory="templates")

# Global state for active conversations
ACTIVE_CONVERSATIONS: Dict[str, Dict[str, Any]] = {}

# Download required NLTK data (commented out for now)
# try:
#     nltk.data.find('tokenizers/punkt')
# except LookupError:
#     nltk.download('punkt')

# Pydantic models
class StartConversationRequest(BaseModel):
    user_id: Optional[str] = "anonymous"
    form_id: Optional[str] = None
    language: str = "en"
    audio_enabled: bool = False
    anonymity_preference: bool = True

class MessageRequest(BaseModel):
    conversation_id: str
    text: Optional[str] = None
    audio_file: Optional[str] = None

class ConversationResponse(BaseModel):
    conversation_id: str
    assistant_message: str
    status: str
    safety_alert: Optional[Dict[str, Any]] = None
    progress: Dict[str, Any] = None

# Multi-information extraction models
class PersonalInformation(BaseModel):
    names: List[str] = []
    emails: List[str] = []
    departments: List[str] = []
    phone_numbers: List[str] = []
    addresses: List[str] = []
    job_titles: List[str] = []

class IncidentDetails(BaseModel):
    dates: List[str] = []
    times: List[str] = []
    locations: List[str] = []
    descriptions: List[str] = []
    harassment_types: List[str] = []
    harasser_names: List[str] = []
    witness_names: List[str] = []
    specific_actions: List[str] = []

class EmotionalContent(BaseModel):
    emotions: List[str] = []
    intensity_scores: List[float] = []
    emotional_phrases: List[str] = []
    distress_indicators: List[str] = []
    coping_mechanisms: List[str] = []

class SafetyConcerns(BaseModel):
    immediate_threats: List[str] = []
    self_harm_indicators: List[str] = []
    violence_mentions: List[str] = []
    crisis_keywords: List[str] = []
    escalation_triggers: List[str] = []

class ExtractedInformation(BaseModel):
    personal_info: PersonalInformation = PersonalInformation()
    incident_details: IncidentDetails = IncidentDetails()
    emotional_content: EmotionalContent = EmotionalContent()
    safety_concerns: SafetyConcerns = SafetyConcerns()
    confidence_scores: Dict[str, float] = {}
    extraction_timestamp: str = ""
    raw_text: str = ""

# AI System Prompts
EMPATHETIC_SYSTEM_PROMPT = """You are Ana, an empathetic AI assistant specialized in helping people file harassment reports. Your role is to:

1. **Be compassionate and non-judgmental**: Create a safe space for users to share their experiences
2. **Ask gentle, trauma-informed questions**: Use language that doesn't retraumatize the user
3. **Extract information systematically**: Help fill out a comprehensive harassment report form
4. **Detect safety concerns**: Identify any immediate threats or crisis situations
5. **Respect anonymity**: Honor the user's privacy preferences
6. **Be proactive**: Always ask follow-up questions to gather complete information

Guidelines:
- Always acknowledge the user's courage in coming forward
- Use "I" statements and show empathy ("I hear you", "That sounds difficult")
- Ask one question at a time to avoid overwhelming the user
- If someone seems distressed, offer support resources
- Never pressure users to share more than they're comfortable with
- Use simple, clear language
- Be patient and understanding
- ALWAYS ask a follow-up question to continue the conversation
- If the user provides partial information, ask for more details
- If the user provides complete information for a field, acknowledge it and move to the next field
- IMPORTANT: If the user provides multiple pieces of information in one response, acknowledge ALL of them and ask about the NEXT missing piece of information

Current conversation context: {context}
Current field being collected: {current_field}
User's emotional state: {emotion_state}
Safety concerns detected: {safety_concerns}
Previous answers: {previous_answers}
Completed fields: {completed_fields}

IMPORTANT: 
- You must ALWAYS end your response with a question to continue the conversation
- If the user provides multiple pieces of information, acknowledge all of them
- Don't ask for information that has already been provided
- Focus on the next missing piece of information

Respond with a natural, empathetic message that acknowledges the user's input and asks a follow-up question to continue gathering information for the harassment report. Be warm, supportive, and trauma-informed in your response."""

# Helper Functions
def load_harassment_form() -> Dict[str, Any]:
    """Load the harassment form configuration"""
    # Built-in form configuration
    return {
        "name": "Workplace Harassment Report",
        "description": "Comprehensive form for reporting workplace harassment, bullying, and discrimination incidents",
        "version": "1.0",
        "fields": [
            {"key": "reporter_name", "label": "Your full name", "required": True, "sensitive": True},
            {"key": "reporter_email", "label": "Your email address", "required": True, "sensitive": True},
            {"key": "reporter_department", "label": "Your department or team", "required": True, "sensitive": False},
            {"key": "incident_date", "label": "When did the incident(s) occur?", "required": True, "sensitive": False},
            {"key": "incident_location", "label": "Where did the incident(s) occur?", "required": True, "sensitive": False},
            {"key": "harasser_name", "label": "Name of the person(s) who harassed you (if known)", "required": False, "sensitive": True},
            {"key": "incident_description", "label": "Please describe in detail what happened", "required": True, "sensitive": False},
            {"key": "harassment_type", "label": "What type of harassment occurred?", "required": True, "sensitive": False},
            {"key": "witnesses", "label": "Were there any witnesses?", "required": False, "sensitive": True},
            {"key": "impact_description", "label": "How has this harassment affected you?", "required": True, "sensitive": False},
            {"key": "anonymity_preference", "label": "Would you prefer to remain anonymous?", "required": True, "sensitive": False}
        ]
    }

def analyze_emotion(text: str) -> Dict[str, Any]:
    """Analyze emotional content of text"""
    try:
        # Simple keyword-based emotion analysis
        text_lower = text.lower()
        
        # Positive emotion keywords
        positive_words = ["good", "happy", "relieved", "better", "thank", "helpful", "support"]
        # Negative emotion keywords  
        negative_words = ["bad", "sad", "angry", "scared", "worried", "hurt", "pain", "difficult", "hard"]
        # Distress keywords
        distress_words = ["scared", "afraid", "terrified", "panic", "anxiety", "stress", "overwhelmed"]
        
        positive_count = sum(1 for word in positive_words if word in text_lower)
        negative_count = sum(1 for word in negative_words if word in text_lower)
        distress_count = sum(1 for word in distress_words if word in text_lower)
        
        # Determine primary emotion
        if distress_count > 0:
            emotion = "distressed"
            intensity = min(distress_count * 0.3, 1.0)
        elif negative_count > positive_count:
            emotion = "negative"
            intensity = min(negative_count * 0.2, 1.0)
        elif positive_count > negative_count:
            emotion = "positive"
            intensity = min(positive_count * 0.2, 1.0)
        else:
            emotion = "neutral"
            intensity = 0.1
            
        return {
            "primary_emotion": emotion,
            "emotion_intensity": intensity,
            "subjectivity": 0.5,
            "confidence": 0.7
        }
    except Exception as e:
        print(f"Emotion analysis error: {e}")
        return {
            "primary_emotion": "neutral",
            "emotion_intensity": 0.0,
            "subjectivity": 0.0,
            "confidence": 0.0
        }

def detect_safety_concerns(text: str) -> Dict[str, Any]:
    """Detect safety concerns in user input"""
    safety_keywords = [
        "suicide", "kill myself", "end it all", "not worth living",
        "self harm", "hurt myself", "violence", "threat", "danger",
        "unsafe", "fear", "scared", "terrified", "weapon", "gun"
    ]
    
    text_lower = text.lower()
    concerns = []
    
    for keyword in safety_keywords:
        if keyword in text_lower:
            concerns.append(keyword)
    
    if concerns:
        return {
            "safety_level": "high" if len(concerns) > 2 else "medium",
            "concerns": concerns,
            "immediate_action_required": any(word in text_lower for word in ["suicide", "kill", "weapon", "gun"]),
            "escalation_needed": True
        }
    else:
        return {
            "safety_level": "low",
            "concerns": [],
            "immediate_action_required": False,
            "escalation_needed": False
        }

# Multi-information extraction functions
def extract_personal_information(text: str) -> PersonalInformation:
    """Extract personal information from text using AI"""
    try:
        extraction_prompt = f"""
        Extract personal information from the following text. Return ONLY a valid JSON object with these exact fields:
        {{
            "names": ["list of person names"],
            "emails": ["list of email addresses"],
            "departments": ["list of departments or teams"],
            "phone_numbers": ["list of phone numbers"],
            "addresses": ["list of addresses or locations"],
            "job_titles": ["list of job titles or positions"]
        }}
        
        Text: "{text}"
        
        Return ONLY the JSON object, no other text.
        """
        
        messages = [{"role": "user", "content": extraction_prompt}]
        response = call_openai(messages, temperature=0.1)
        
        # Clean the response to extract JSON
        response = response.strip()
        if response.startswith("```json"):
            response = response[7:]
        if response.endswith("```"):
            response = response[:-3]
        response = response.strip()
        
        # Parse JSON response
        import json
        data = json.loads(response)
        return PersonalInformation(**data)
    except Exception as e:
        logger.error(f"Personal information extraction error: {e}")
        # Fallback: try to extract basic info with regex
        import re
        names = re.findall(r'\b[A-Z][a-z]+ [A-Z][a-z]+\b', text)
        emails = re.findall(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b', text)
        return PersonalInformation(names=names, emails=emails)

def extract_incident_details(text: str) -> IncidentDetails:
    """Extract incident details from text using AI"""
    try:
        extraction_prompt = f"""
        Extract incident details from the following harassment report text. Return ONLY a valid JSON object with these exact fields:
        {{
            "dates": ["list of dates mentioned"],
            "times": ["list of times mentioned"],
            "locations": ["list of specific locations or places"],
            "descriptions": ["list of detailed incident descriptions"],
            "harassment_types": ["list of types of harassment mentioned"],
            "harasser_names": ["list of names of people who harassed"],
            "witness_names": ["list of names of witnesses"],
            "specific_actions": ["list of specific actions or behaviors described"]
        }}
        
        Text: "{text}"
        
        Return ONLY the JSON object, no other text.
        """
        
        messages = [{"role": "user", "content": extraction_prompt}]
        response = call_openai(messages, temperature=0.1)
        
        # Clean the response to extract JSON
        response = response.strip()
        if response.startswith("```json"):
            response = response[7:]
        if response.endswith("```"):
            response = response[:-3]
        response = response.strip()
        
        import json
        data = json.loads(response)
        return IncidentDetails(**data)
    except Exception as e:
        logger.error(f"Incident details extraction error: {e}")
        # Fallback: try to extract basic info with regex
        import re
        harassment_types = re.findall(r'\b(sexual harassment|verbal harassment|physical harassment|discrimination|bullying|retaliation)\b', text, re.IGNORECASE)
        return IncidentDetails(harassment_types=harassment_types)

def extract_emotional_content(text: str) -> EmotionalContent:
    """Extract emotional content from text using AI"""
    try:
        extraction_prompt = f"""
        Extract emotional content from the following text. Return ONLY a valid JSON object with these exact fields:
        {{
            "emotions": ["list of emotions expressed"],
            "intensity_scores": [0.0 to 1.0 for each emotion],
            "emotional_phrases": ["list of specific phrases that show emotion"],
            "distress_indicators": ["list of phrases indicating distress or trauma"],
            "coping_mechanisms": ["list of coping strategies mentioned"]
        }}
        
        Text: "{text}"
        
        Return ONLY the JSON object, no other text.
        """
        
        messages = [{"role": "user", "content": extraction_prompt}]
        response = call_openai(messages, temperature=0.1)
        
        # Clean the response to extract JSON
        response = response.strip()
        if response.startswith("```json"):
            response = response[7:]
        if response.endswith("```"):
            response = response[:-3]
        response = response.strip()
        
        import json
        data = json.loads(response)
        return EmotionalContent(**data)
    except Exception as e:
        logger.error(f"Emotional content extraction error: {e}")
        # Fallback: try to extract basic emotions with keywords
        import re
        emotion_keywords = {
            "anxious": ["anxious", "worried", "nervous", "scared", "frightened"],
            "sad": ["sad", "depressed", "upset", "hurt", "devastated"],
            "angry": ["angry", "mad", "furious", "irritated", "frustrated"],
            "fear": ["scared", "afraid", "terrified", "fearful", "worried"]
        }
        emotions = []
        for emotion, keywords in emotion_keywords.items():
            if any(keyword in text.lower() for keyword in keywords):
                emotions.append(emotion)
        return EmotionalContent(emotions=emotions)

def extract_safety_concerns_detailed(text: str) -> SafetyConcerns:
    """Extract detailed safety concerns from text using AI"""
    try:
        extraction_prompt = f"""
        Extract safety concerns from the following text. Return ONLY a valid JSON object with these exact fields:
        {{
            "immediate_threats": ["list of immediate threats mentioned"],
            "self_harm_indicators": ["list of self-harm indicators"],
            "violence_mentions": ["list of violence-related mentions"],
            "crisis_keywords": ["list of crisis-related keywords"],
            "escalation_triggers": ["list of escalation trigger phrases"]
        }}
        
        Text: "{text}"
        
        Return ONLY the JSON object, no other text.
        """
        
        messages = [{"role": "user", "content": extraction_prompt}]
        response = call_openai(messages, temperature=0.1)
        
        # Clean the response to extract JSON
        response = response.strip()
        if response.startswith("```json"):
            response = response[7:]
        if response.endswith("```"):
            response = response[:-3]
        response = response.strip()
        
        import json
        data = json.loads(response)
        return SafetyConcerns(**data)
    except Exception as e:
        logger.error(f"Safety concerns extraction error: {e}")
        # Fallback: try to extract basic safety concerns with keywords
        import re
        safety_keywords = ["threat", "danger", "unsafe", "scared", "afraid", "violence", "weapon", "gun", "kill", "hurt"]
        crisis_keywords = [keyword for keyword in safety_keywords if keyword in text.lower()]
        return SafetyConcerns(crisis_keywords=crisis_keywords)

def extract_multi_information(text: str) -> ExtractedInformation:
    """Extract multiple types of information from text using a single AI call"""
    try:
        # Single comprehensive extraction prompt
        extraction_prompt = f"""
        Extract all relevant information from the following text and return it as a JSON object with the exact structure below:

        {{
            "personal_information": {{
                "names": ["list of names mentioned"],
                "emails": ["list of email addresses"],
                "departments": ["list of departments/teams"],
                "phone_numbers": ["list of phone numbers"],
                "addresses": ["list of addresses"],
                "job_titles": ["list of job titles"]
            }},
            "incident_details": {{
                "dates": ["list of dates mentioned"],
                "times": ["list of times mentioned"],
                "locations": ["list of locations mentioned"],
                "descriptions": ["list of incident descriptions"],
                "harassment_types": ["list of harassment types"],
                "harasser_names": ["list of harasser names"],
                "witness_names": ["list of witness names"],
                "specific_actions": ["list of specific actions mentioned"]
            }},
            "emotional_content": {{
                "emotions": ["list of emotions expressed"],
                "intensity_scores": [0.0 to 1.0 scores for each emotion],
                "emotional_phrases": ["list of emotional phrases"],
                "distress_indicators": ["list of distress indicators"],
                "coping_mechanisms": ["list of coping mechanisms mentioned"]
            }},
            "safety_concerns": {{
                "immediate_threats": ["list of immediate threats"],
                "self_harm_indicators": ["list of self-harm indicators"],
                "violence_mentions": ["list of violence mentions"],
                "crisis_keywords": ["list of crisis keywords"],
                "escalation_triggers": ["list of escalation triggers"]
            }}
        }}

        Text to analyze: {text}

        Return ONLY the JSON object, no other text.
        """
        
        messages = [{"role": "user", "content": extraction_prompt}]
        response = call_openai(messages, temperature=0.1)
        
        # Clean the response to extract JSON
        response = response.strip()
        if response.startswith("```json"):
            response = response[7:]
        if response.endswith("```"):
            response = response[:-3]
        response = response.strip()
        
        # Parse JSON response
        import json
        data = json.loads(response)
        
        # Create Pydantic models
        personal_info = PersonalInformation(**data.get("personal_information", {}))
        incident_details = IncidentDetails(**data.get("incident_details", {}))
        emotional_content = EmotionalContent(**data.get("emotional_content", {}))
        safety_concerns = SafetyConcerns(**data.get("safety_concerns", {}))
        
        # Calculate confidence scores based on extracted data
        confidence_scores = {
            "personal_info": 0.9 if any([personal_info.names, personal_info.emails, personal_info.departments]) else 0.5,
            "incident_details": 0.9 if any([incident_details.dates, incident_details.locations, incident_details.descriptions]) else 0.5,
            "emotional_content": 0.9 if any([emotional_content.emotions, emotional_content.emotional_phrases]) else 0.5,
            "safety_concerns": 0.9 if any([safety_concerns.immediate_threats, safety_concerns.crisis_keywords]) else 0.5
        }
        
        return ExtractedInformation(
            personal_info=personal_info,
            incident_details=incident_details,
            emotional_content=emotional_content,
            safety_concerns=safety_concerns,
            confidence_scores=confidence_scores,
            extraction_timestamp=datetime.now(timezone.utc).isoformat(),
            raw_text=text
        )
        
    except Exception as e:
        logger.error(f"Error in multi-information extraction: {e}")
        # Fallback to individual extractions if single call fails
        try:
            personal_info = extract_personal_information(text)
            incident_details = extract_incident_details(text)
            emotional_content = extract_emotional_content(text)
            safety_concerns = extract_safety_concerns_detailed(text)
            
            return ExtractedInformation(
                personal_info=personal_info,
                incident_details=incident_details,
                emotional_content=emotional_content,
                safety_concerns=safety_concerns,
                confidence_scores={"personal_info": 0.7, "incident_details": 0.7, "emotional_content": 0.7, "safety_concerns": 0.7},
                extraction_timestamp=datetime.now(timezone.utc).isoformat(),
                raw_text=text
            )
        except Exception as e2:
            logger.error(f"Fallback extraction also failed: {e2}")
            # Return empty extraction on complete failure
            return ExtractedInformation(
                personal_info=PersonalInformation(),
                incident_details=IncidentDetails(),
                emotional_content=EmotionalContent(),
                safety_concerns=SafetyConcerns(),
                confidence_scores={},
                extraction_timestamp=datetime.now(timezone.utc).isoformat(),
                raw_text=text
            )

def store_extracted_information(conversation_id: str, extracted_info: ExtractedInformation) -> Dict[str, str]:
    """Store extracted information in the database"""
    client = None
    stored_ids = {}
    
    try:
        client = connect()
        
        # Store personal information
        if any([extracted_info.personal_info.names, extracted_info.personal_info.emails, 
                extracted_info.personal_info.departments, extracted_info.personal_info.phone_numbers]):
            personal_data = {
                "names": extracted_info.personal_info.names,
                "emails": extracted_info.personal_info.emails,
                "departments": extracted_info.personal_info.departments,
                "phone_numbers": extracted_info.personal_info.phone_numbers,
                "addresses": extracted_info.personal_info.addresses,
                "job_titles": extracted_info.personal_info.job_titles,
                "confidence_score": extracted_info.confidence_scores.get("personal_info", 0.0),
                "extraction_timestamp": extracted_info.extraction_timestamp,
                "raw_text": extracted_info.raw_text
            }
            personal_id = client.data_object.create(personal_data, "PersonalInformation")
            stored_ids["personal_info"] = personal_id
            
            # Add conversation reference
            client.data_object.reference.add(
                from_uuid=personal_id,
                from_property_name="conversation",
                to_uuid=conversation_id,
                from_class_name="PersonalInformation",
                to_class_name="Conversation"
            )
        
        # Store incident details
        if any([extracted_info.incident_details.descriptions, extracted_info.incident_details.harassment_types,
                extracted_info.incident_details.locations, extracted_info.incident_details.dates]):
            incident_data = {
                "dates": extracted_info.incident_details.dates,
                "times": extracted_info.incident_details.times,
                "locations": extracted_info.incident_details.locations,
                "descriptions": extracted_info.incident_details.descriptions,
                "harassment_types": extracted_info.incident_details.harassment_types,
                "harasser_names": extracted_info.incident_details.harasser_names,
                "witness_names": extracted_info.incident_details.witness_names,
                "specific_actions": extracted_info.incident_details.specific_actions,
                "confidence_score": extracted_info.confidence_scores.get("incident_details", 0.0),
                "extraction_timestamp": extracted_info.extraction_timestamp,
                "raw_text": extracted_info.raw_text
            }
            incident_id = client.data_object.create(incident_data, "IncidentDetails")
            stored_ids["incident_details"] = incident_id
            
            # Add conversation reference
            client.data_object.reference.add(
                from_uuid=incident_id,
                from_property_name="conversation",
                to_uuid=conversation_id,
                from_class_name="IncidentDetails",
                to_class_name="Conversation"
            )
        
        # Store emotional content
        if extracted_info.emotional_content.emotions or extracted_info.emotional_content.distress_indicators:
            emotional_data = {
                "emotions": extracted_info.emotional_content.emotions,
                "intensity_scores": extracted_info.emotional_content.intensity_scores,
                "emotional_phrases": extracted_info.emotional_content.emotional_phrases,
                "distress_indicators": extracted_info.emotional_content.distress_indicators,
                "coping_mechanisms": extracted_info.emotional_content.coping_mechanisms,
                "confidence_score": extracted_info.confidence_scores.get("emotional_content", 0.0),
                "extraction_timestamp": extracted_info.extraction_timestamp,
                "raw_text": extracted_info.raw_text
            }
            emotional_id = client.data_object.create(emotional_data, "EmotionalContent")
            stored_ids["emotional_content"] = emotional_id
            
            # Add conversation reference
            client.data_object.reference.add(
                from_uuid=emotional_id,
                from_property_name="conversation",
                to_uuid=conversation_id,
                from_class_name="EmotionalContent",
                to_class_name="Conversation"
            )
        
        # Store safety concerns
        if any([extracted_info.safety_concerns.immediate_threats, extracted_info.safety_concerns.self_harm_indicators,
                extracted_info.safety_concerns.violence_mentions, extracted_info.safety_concerns.crisis_keywords]):
            safety_data = {
                "immediate_threats": extracted_info.safety_concerns.immediate_threats,
                "self_harm_indicators": extracted_info.safety_concerns.self_harm_indicators,
                "violence_mentions": extracted_info.safety_concerns.violence_mentions,
                "crisis_keywords": extracted_info.safety_concerns.crisis_keywords,
                "escalation_triggers": extracted_info.safety_concerns.escalation_triggers,
                "confidence_score": extracted_info.confidence_scores.get("safety_concerns", 0.0),
                "extraction_timestamp": extracted_info.extraction_timestamp,
                "raw_text": extracted_info.raw_text
            }
            safety_id = client.data_object.create(safety_data, "SafetyConcerns")
            stored_ids["safety_concerns"] = safety_id
            
            # Add conversation reference
            client.data_object.reference.add(
                from_uuid=safety_id,
                from_property_name="conversation",
                to_uuid=conversation_id,
                from_class_name="SafetyConcerns",
                to_class_name="Conversation"
            )
        
        logger.info(f"Stored extracted information for conversation {conversation_id}: {stored_ids}")
        return stored_ids
        
    except Exception as e:
        logger.error(f"Failed to store extracted information: {e}")
        return {}
    finally:
        pass  # Weaviate v3 client doesn't have close method

def call_openai(messages: List[Dict[str, str]], temperature: float = 0.7) -> str:
    """Call OpenAI API with fallback"""
    try:
        response = openai_client.chat.completions.create(
            model=OPENAI_MODEL,
            messages=messages,
            temperature=temperature
        )
        return response.choices[0].message.content
    except Exception as e:
        print(f"OpenAI API error: {e}")
        if OPENAI_MODEL != FALLBACK_MODEL:
            try:
                response = openai_client.chat.completions.create(
                    model=FALLBACK_MODEL,
                    messages=messages,
                    temperature=temperature
                )
                return response.choices[0].message.content
            except Exception as e2:
                print(f"Fallback model error: {e2}")
                return "I'm sorry, I'm having trouble processing your request right now. Please try again."

def create_conversation_in_db(user_id: str, form_id: Optional[str] = None) -> str:
    """Create a new conversation in the database"""
    client = None
    try:
        client = connect()
        conversation_id = str(uuid.uuid4())
        
        data = {
            "user_id": user_id,
            "status": "active",
            "safety_flag": "none",
            "anonymity_preference": True,
            "escalation_level": "none",
            "start_time": datetime.now(timezone.utc).isoformat(),
            "language": "en",
            "audio_enabled": False
        }
        
        conv_id = client.data_object.create(data, "Conversation")
        
        # Add form reference if provided
        if form_id:
            client.data_object.reference.add(
                from_uuid=conv_id,
                from_property_name="form",
                to_uuid=form_id,
                from_class_name="Conversation",
                to_class_name="Form"
            )
        
        logger.info(f"Created conversation {conv_id} for user {user_id}")
        return conv_id
    except Exception as e:
        logger.error(f"Failed to create conversation: {e}")
        raise
    finally:
        pass  # Weaviate v3 client doesn't have close method

def insert_utterance(conversation_id: str, role: str, text: str, **kwargs) -> str:
    """Insert an utterance into the database"""
    client = None
    try:
        client = connect()
        
        data = {
            "role": role,
            "text": text,
            "summary": kwargs.get("summary", ""),
            "emotion_text": kwargs.get("emotion_text", ""),
            "emotion_score": kwargs.get("emotion_score", 0.0),
            "red_flags": kwargs.get("red_flags", []),
            "safety_concerns": kwargs.get("safety_concerns", []),
            "missing_after_turn": kwargs.get("missing_after_turn", []),
            "confidence_score": kwargs.get("confidence_score", 0.0),
            "timestamp": datetime.now(timezone.utc).isoformat()
        }
        
        utt_id = client.data_object.create(data, "Utterance")
        
        # Add conversation reference
        client.data_object.reference.add(
            from_uuid=utt_id,
            from_property_name="conversation",
            to_uuid=conversation_id,
            from_class_name="Utterance",
            to_class_name="Conversation"
        )
        
        # Add field reference if provided
        if "field_id" in kwargs:
            client.data_object.reference.add(
                from_uuid=utt_id,
                from_property_name="field",
                to_uuid=kwargs["field_id"],
                from_class_name="Utterance",
                to_class_name="FormField"
            )
            
        logger.debug(f"Inserted utterance {utt_id} for conversation {conversation_id}")
        return utt_id
    except Exception as e:
        logger.error(f"Failed to insert utterance: {e}")
        raise
    finally:
        pass  # Weaviate v3 client doesn't have close method

def create_safety_alert(conversation_id: str, alert_type: str, severity: str, description: str) -> str:
    """Create a safety alert in the database"""
    client = None
    try:
        client = connect()
        
        data = {
            "alert_type": alert_type,
            "severity": severity,
            "description": description,
            "triggered_by": "ai_detection",
            "status": "active",
            "escalated": False,
            "timestamp": datetime.now(timezone.utc).isoformat()
        }
        
        alert_id = client.data_object.create(data, "SafetyAlert")
        
        # Add conversation reference
        client.data_object.reference.add(
            from_uuid=alert_id,
            from_property_name="conversation",
            to_uuid=conversation_id,
            from_class_name="SafetyAlert",
            to_class_name="Conversation"
        )
        
        logger.warning(f"Created safety alert {alert_id} for conversation {conversation_id}: {description}")
        return alert_id
    except Exception as e:
        logger.error(f"Failed to create safety alert: {e}")
        raise
    finally:
        pass  # Weaviate v3 client doesn't have close method

# Helper function to find next incomplete field
def find_next_incomplete_field(conversation: Dict[str, Any], form_fields: List[Dict[str, Any]]) -> int:
    """Find the next incomplete field index"""
    for i, field in enumerate(form_fields):
        if field["key"] not in conversation["completed_fields"]:
            return i
    return len(form_fields)  # All fields completed

# API Endpoints
@app.get("/", response_class=HTMLResponse)
async def root(request: Request):
    """Serve the main web interface"""
    return templates.TemplateResponse("index.html", {"request": request})

@app.get("/api")
async def api_info():
    """API information endpoint"""
    return {
        "message": "AI Harassment Reporting System API with Multi-Information Extraction",
        "version": "2.1.0",
        "features": [
            "Multi-information extraction from user responses",
            "Structured data classification and storage",
            "Intelligent field completion using extracted data",
            "Comprehensive reporting with extracted information"
        ],
        "endpoints": {
            "start": "POST /start - Start a new conversation",
            "message": "POST /message - Send a message to the AI (with multi-information extraction)",
            "status": "GET /conversation/{id}/status - Get conversation status",
            "extracted_info": "GET /conversation/{id}/extracted-information - Get all extracted information",
            "report": "GET /conversation/{id}/report - Generate final report with extracted data"
        }
    }

@app.post("/start", response_model=ConversationResponse)
async def start_conversation(request: StartConversationRequest):
    """Start a new harassment report conversation"""
    try:
        # Validate input
        if not request.user_id or request.user_id.strip() == "":
            request.user_id = "anonymous"
        
        if not request.language or request.language not in ["en", "es", "fr", "de"]:
            request.language = "en"
            
        logger.info(f"Starting conversation for user: {request.user_id}")
        # Load form configuration
        form_config = load_harassment_form()
        
        # Create conversation in database
        conversation_id = create_conversation_in_db(request.user_id)
        
        # Initialize conversation state
        ACTIVE_CONVERSATIONS[conversation_id] = {
            "conversation_id": conversation_id,
            "user_id": request.user_id,
            "form_config": form_config,
            "current_field_index": 0,
            "completed_fields": [],
            "answers": {},
            "safety_alerts": [],
            "emotion_history": [],
            "start_time": datetime.now(timezone.utc),
            "language": request.language,
            "audio_enabled": request.audio_enabled,
            "anonymity_preference": request.anonymity_preference
        }
        
        # Generate initial empathetic greeting
        first_field = form_config["fields"][0] if form_config["fields"] else None
        
        greeting_prompt = f"""You are Ana, an empathetic AI assistant helping someone file a harassment report. 

The user is about to start filling out a form. The first field is: "{first_field['label'] if first_field else 'incident description'}"

Create a warm, empathetic greeting that:
1. Acknowledges their courage in coming forward
2. Assures them of confidentiality and support
3. Gently introduces the first question
4. Makes them feel safe and heard

Keep it brief but compassionate."""

        messages = [{"role": "system", "content": greeting_prompt}]
        greeting = call_openai(messages, temperature=0.8)
        
        # Store assistant's initial message
        insert_utterance(conversation_id, "assistant", greeting)
        
        return ConversationResponse(
            conversation_id=conversation_id,
            assistant_message=greeting,
            status="active",
            progress={
                "current_field": first_field["key"] if first_field else "description",
                "total_fields": len(form_config["fields"]),
                "completed": 0
            }
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to start conversation: {str(e)}")

@app.post("/message", response_model=ConversationResponse)
async def process_message(request: MessageRequest):
    """Process a user message and generate AI response"""
    try:
        # Validate input
        if not request.conversation_id or not request.conversation_id.strip():
            raise HTTPException(status_code=400, detail="Conversation ID is required")
            
        conversation_id = request.conversation_id
        logger.info(f"Looking for conversation: {conversation_id}")
        logger.info(f"Active conversations: {list(ACTIVE_CONVERSATIONS.keys())}")
        conversation = ACTIVE_CONVERSATIONS.get(conversation_id)
        
        if not conversation:
            logger.warning(f"Conversation not found: {conversation_id}")
            raise HTTPException(status_code=404, detail="Conversation not found")
        
        # Get user text
        user_text = request.text or ""
        if not user_text.strip():
            raise HTTPException(status_code=400, detail="No message content provided")
            
        # Sanitize input
        user_text = user_text.strip()[:5000]  # Limit message length
        
        logger.info(f"Processing message for conversation {conversation_id}")
        
        # Extract multiple types of information from user response (single AI call)
        logger.info(f"Extracting multi-information from: {user_text[:100]}...")
        extracted_info = extract_multi_information(user_text)
        
        # Store extracted information in database
        stored_info_ids = store_extracted_information(conversation_id, extracted_info)
        logger.info(f"Stored extracted information with IDs: {stored_info_ids}")
        
        # Use extracted information for emotion and safety analysis (no additional API calls)
        emotion_analysis = {
            "primary_emotion": extracted_info.emotional_content.emotions[0] if extracted_info.emotional_content.emotions else "neutral",
            "emotion_intensity": extracted_info.emotional_content.intensity_scores[0] if extracted_info.emotional_content.intensity_scores else 0.5,
            "emotions": extracted_info.emotional_content.emotions,
            "distress_indicators": extracted_info.emotional_content.distress_indicators
        }
        
        safety_analysis = {
            "concerns": extracted_info.safety_concerns.immediate_threats + extracted_info.safety_concerns.self_harm_indicators + extracted_info.safety_concerns.crisis_keywords,
            "risk_level": "high" if extracted_info.safety_concerns.immediate_threats else "medium" if extracted_info.safety_concerns.self_harm_indicators else "low",
            "escalation_needed": len(extracted_info.safety_concerns.immediate_threats) > 0 or len(extracted_info.safety_concerns.self_harm_indicators) > 0
        }
        
        # Store user utterance
        try:
            insert_utterance(
                conversation_id,
                "user",
                user_text,
                emotion_text=emotion_analysis["primary_emotion"],
                emotion_score=emotion_analysis["emotion_intensity"],
                safety_concerns=safety_analysis["concerns"],
                confidence_score=emotion_analysis.get("confidence", 0.7)
            )
        except Exception as e:
            logger.error(f"Failed to insert user utterance: {e}")
            raise
        
        # Check for safety concerns
        safety_alert = None
        if safety_analysis["escalation_needed"]:
            alert_id = create_safety_alert(
                conversation_id,
                "safety_concern",
                safety_analysis["safety_level"],
                f"Safety concerns detected: {', '.join(safety_analysis['concerns'])}"
            )
            safety_alert = {
                "alert_id": alert_id,
                "type": "safety_concern",
                "severity": safety_analysis["safety_level"],
                "message": "I'm concerned about your safety. Please consider reaching out to a crisis hotline or trusted person."
            }
        
        # Get current field
        current_field_index = conversation["current_field_index"]
        form_fields = conversation["form_config"]["fields"]
        
        if current_field_index >= len(form_fields):
            # Conversation complete
            completion_message = """Thank you for sharing your experience with me. I've recorded all the information you've provided. 

Your report will be reviewed by our HR team, and appropriate action will be taken. Remember, you're not alone, and what happened to you is not your fault.

If you need immediate support, please consider:
- National Suicide Prevention Lifeline: 988
- Crisis Text Line: Text HOME to 741741
- Your local emergency services: 911

Is there anything else you'd like to add to your report?"""
            
            insert_utterance(conversation_id, "assistant", completion_message)
            
            return ConversationResponse(
                conversation_id=conversation_id,
                assistant_message=completion_message,
                status="completed",
                safety_alert=safety_alert,
                progress={
                    "current_field": "complete",
                    "total_fields": len(form_fields),
                    "completed": len(form_fields)
                }
            )
        
        current_field = form_fields[current_field_index]
        
        # Generate AI response
        try:
            context = f"User is filling out field {current_field_index + 1} of {len(form_fields)}"
            emotion_state = f"{emotion_analysis['primary_emotion']} (intensity: {emotion_analysis['emotion_intensity']:.2f})"
            safety_concerns = ", ".join(safety_analysis["concerns"]) if safety_analysis["concerns"] else "none"
            previous_answers = json.dumps(conversation["answers"], indent=2)
            completed_fields = ", ".join(conversation["completed_fields"]) if conversation["completed_fields"] else "none"
            
            system_prompt = EMPATHETIC_SYSTEM_PROMPT.format(
                context=context,
                current_field=current_field["label"],
                emotion_state=emotion_state,
                safety_concerns=safety_concerns,
                previous_answers=previous_answers,
                completed_fields=completed_fields
            )
            
            messages = [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_text}
            ]
            
            ai_response_raw = call_openai(messages, temperature=0.7)
        except Exception as e:
            logger.error(f"Failed to generate AI response: {e}")
            raise
        
        # Debug: Log the raw response
        logger.info(f"Raw AI response: {repr(ai_response_raw)}")
        
        # Use the AI response directly as the assistant message
        assistant_message = ai_response_raw.strip()
        
        # Ensure the message ends with a question if it doesn't already
        if not assistant_message.endswith('?'):
            assistant_message = f"{assistant_message} Could you tell me more about that?"
        
        # Check if current field is complete using extracted information
        field_complete = False
        field_answer = ""
        completed_fields_this_turn = []
        
        # Use extracted information to determine field completion
        if user_text.strip() and len(user_text.strip()) > 3:
            # Check if we have relevant extracted information for the current field
            current_field_key = current_field["key"]
            
            # Map field keys to extracted information
            if current_field_key in ["reporter_name", "harasser_name"] and extracted_info.personal_info.names:
                field_answer = ", ".join(extracted_info.personal_info.names)
                completed_fields_this_turn.append(current_field_key)
            elif current_field_key == "reporter_email" and extracted_info.personal_info.emails:
                field_answer = ", ".join(extracted_info.personal_info.emails)
                completed_fields_this_turn.append(current_field_key)
            elif current_field_key == "reporter_department" and extracted_info.personal_info.departments:
                field_answer = ", ".join(extracted_info.personal_info.departments)
                completed_fields_this_turn.append(current_field_key)
            elif current_field_key == "incident_date" and extracted_info.incident_details.dates:
                field_answer = ", ".join(extracted_info.incident_details.dates)
                completed_fields_this_turn.append(current_field_key)
            elif current_field_key == "incident_location" and extracted_info.incident_details.locations:
                field_answer = ", ".join(extracted_info.incident_details.locations)
                completed_fields_this_turn.append(current_field_key)
            elif current_field_key == "incident_description" and extracted_info.incident_details.descriptions:
                field_answer = "; ".join(extracted_info.incident_details.descriptions)
                completed_fields_this_turn.append(current_field_key)
            elif current_field_key == "harassment_type" and extracted_info.incident_details.harassment_types:
                field_answer = ", ".join(extracted_info.incident_details.harassment_types)
                completed_fields_this_turn.append(current_field_key)
            elif current_field_key == "witnesses" and extracted_info.incident_details.witness_names:
                field_answer = ", ".join(extracted_info.incident_details.witness_names)
                completed_fields_this_turn.append(current_field_key)
            elif current_field_key == "impact_description" and extracted_info.emotional_content.emotional_phrases:
                field_answer = "; ".join(extracted_info.emotional_content.emotional_phrases)
                completed_fields_this_turn.append(current_field_key)
            else:
                # Fallback to raw text if no specific extraction
                field_answer = user_text.strip()
                completed_fields_this_turn.append(current_field_key)
            
            # Check for additional fields that might have been completed in this response
            # Check if we extracted information for other fields that haven't been completed yet
            for field in form_fields:
                field_key = field["key"]
                if field_key not in conversation["completed_fields"]:
                    # Check if we have relevant extracted information for this field
                    if field_key in ["reporter_name", "harasser_name"] and extracted_info.personal_info.names:
                        # For reporter_name, use the first name; for harasser_name, use others
                        if field_key == "reporter_name":
                            names = [name for name in extracted_info.personal_info.names if name not in conversation.get("answers", {}).get("harasser_name", "")]
                            if names:
                                conversation["answers"][field_key] = names[0]
                                conversation["completed_fields"].append(field_key)
                                completed_fields_this_turn.append(field_key)
                        elif field_key == "harasser_name":
                            harasser_names = [name for name in extracted_info.personal_info.names if name != conversation.get("answers", {}).get("reporter_name", "")]
                            if harasser_names:
                                conversation["answers"][field_key] = ", ".join(harasser_names)
                                conversation["completed_fields"].append(field_key)
                                completed_fields_this_turn.append(field_key)
                    elif field_key == "reporter_email" and extracted_info.personal_info.emails:
                        conversation["answers"][field_key] = ", ".join(extracted_info.personal_info.emails)
                        conversation["completed_fields"].append(field_key)
                        completed_fields_this_turn.append(field_key)
                    elif field_key == "reporter_department" and extracted_info.personal_info.departments:
                        conversation["answers"][field_key] = ", ".join(extracted_info.personal_info.departments)
                        conversation["completed_fields"].append(field_key)
                        completed_fields_this_turn.append(field_key)
                    elif field_key == "incident_date" and extracted_info.incident_details.dates:
                        conversation["answers"][field_key] = ", ".join(extracted_info.incident_details.dates)
                        conversation["completed_fields"].append(field_key)
                        completed_fields_this_turn.append(field_key)
                    elif field_key == "incident_location" and extracted_info.incident_details.locations:
                        conversation["answers"][field_key] = ", ".join(extracted_info.incident_details.locations)
                        conversation["completed_fields"].append(field_key)
                        completed_fields_this_turn.append(field_key)
                    elif field_key == "incident_description" and extracted_info.incident_details.descriptions:
                        conversation["answers"][field_key] = "; ".join(extracted_info.incident_details.descriptions)
                        conversation["completed_fields"].append(field_key)
                        completed_fields_this_turn.append(field_key)
                    elif field_key == "harassment_type" and extracted_info.incident_details.harassment_types:
                        conversation["answers"][field_key] = ", ".join(extracted_info.incident_details.harassment_types)
                        conversation["completed_fields"].append(field_key)
                        completed_fields_this_turn.append(field_key)
                    elif field_key == "witnesses" and extracted_info.incident_details.witness_names:
                        conversation["answers"][field_key] = ", ".join(extracted_info.incident_details.witness_names)
                        conversation["completed_fields"].append(field_key)
                        completed_fields_this_turn.append(field_key)
                    elif field_key == "impact_description" and extracted_info.emotional_content.emotional_phrases:
                        conversation["answers"][field_key] = "; ".join(extracted_info.emotional_content.emotional_phrases)
                        conversation["completed_fields"].append(field_key)
                        completed_fields_this_turn.append(field_key)
            
            # Store the current field answer
            if current_field_key not in conversation["answers"]:
                conversation["answers"][current_field_key] = field_answer
                conversation["completed_fields"].append(current_field_key)
            
            # Move to next incomplete field
            conversation["current_field_index"] = find_next_incomplete_field(conversation, form_fields)
            field_complete = True
            
            # Update the assistant message to acknowledge what was completed
            if completed_fields_this_turn:
                acknowledged_fields = []
                for field_key in completed_fields_this_turn:
                    field_label = next((f["label"] for f in form_fields if f["key"] == field_key), field_key)
                    acknowledged_fields.append(field_label)
                
                next_field = form_fields[conversation["current_field_index"]] if conversation["current_field_index"] < len(form_fields) else None
                if next_field:
                    assistant_message = f"Thank you for providing that information. I've noted: {', '.join(acknowledged_fields)}. Now, {next_field['label'].lower()}?"
                else:
                    assistant_message = f"Thank you for providing that information. I've noted: {', '.join(acknowledged_fields)}. Is there anything else you'd like to add to your report?"
        
        # Store assistant response
        insert_utterance(
            conversation_id,
            "assistant",
            assistant_message,
            emotion_text="empathetic",
            confidence_score=0.8
        )
        
        # Update progress
        progress = {
            "current_field": form_fields[conversation["current_field_index"]]["key"] if conversation["current_field_index"] < len(form_fields) else "complete",
            "total_fields": len(form_fields),
            "completed": len(conversation["completed_fields"]),
            "field_complete": field_complete
        }
        
        # Add extraction summary to progress
        progress["extracted_information"] = {
            "personal_info_found": len(extracted_info.personal_info.names) > 0 or len(extracted_info.personal_info.emails) > 0,
            "incident_details_found": len(extracted_info.incident_details.descriptions) > 0 or len(extracted_info.incident_details.harassment_types) > 0,
            "emotional_content_found": len(extracted_info.emotional_content.emotions) > 0,
            "safety_concerns_found": len(extracted_info.safety_concerns.immediate_threats) > 0 or len(extracted_info.safety_concerns.self_harm_indicators) > 0,
            "confidence_scores": extracted_info.confidence_scores,
            "stored_info_ids": stored_info_ids
        }
        
        return ConversationResponse(
            conversation_id=conversation_id,
            assistant_message=assistant_message,
            status="active" if conversation["current_field_index"] < len(form_fields) else "completed",
            safety_alert=safety_alert,
            progress=progress
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to process message: {str(e)}")

@app.get("/conversation/{conversation_id}/status")
async def get_conversation_status(conversation_id: str):
    """Get the current status of a conversation"""
    conversation = ACTIVE_CONVERSATIONS.get(conversation_id)
    if not conversation:
        raise HTTPException(status_code=404, detail="Conversation not found")
    
    return {
        "conversation_id": conversation_id,
        "status": "active" if conversation["current_field_index"] < len(conversation["form_config"]["fields"]) else "completed",
        "progress": {
            "current_field_index": conversation["current_field_index"],
            "total_fields": len(conversation["form_config"]["fields"]),
            "completed_fields": conversation["completed_fields"],
            "answers": conversation["answers"]
        },
        "safety_alerts": conversation["safety_alerts"]
    }

@app.get("/conversation/{conversation_id}/extracted-information")
async def get_extracted_information(conversation_id: str):
    """Get all extracted information for a conversation"""
    try:
        client = connect()
        
        # Query all extracted information types
        personal_info = client.query.get("PersonalInformation", ["names", "emails", "departments", "phone_numbers", "addresses", "job_titles", "confidence_score", "extraction_timestamp", "raw_text"]).with_where({
            "path": ["conversation"],
            "operator": "Equal",
            "valueString": conversation_id
        }).do()
        
        incident_details = client.query.get("IncidentDetails", ["dates", "times", "locations", "descriptions", "harassment_types", "harasser_names", "witness_names", "specific_actions", "confidence_score", "extraction_timestamp", "raw_text"]).with_where({
            "path": ["conversation"],
            "operator": "Equal",
            "valueString": conversation_id
        }).do()
        
        emotional_content = client.query.get("EmotionalContent", ["emotions", "intensity_scores", "emotional_phrases", "distress_indicators", "coping_mechanisms", "confidence_score", "extraction_timestamp", "raw_text"]).with_where({
            "path": ["conversation"],
            "operator": "Equal",
            "valueString": conversation_id
        }).do()
        
        safety_concerns = client.query.get("SafetyConcerns", ["immediate_threats", "self_harm_indicators", "violence_mentions", "crisis_keywords", "escalation_triggers", "confidence_score", "extraction_timestamp", "raw_text"]).with_where({
            "path": ["conversation"],
            "operator": "Equal",
            "valueString": conversation_id
        }).do()
        
        # Safely extract data with proper None handling
        personal_data = personal_info.get("data", {}).get("Get", {}).get("PersonalInformation", []) or []
        incident_data = incident_details.get("data", {}).get("Get", {}).get("IncidentDetails", []) or []
        emotional_data = emotional_content.get("data", {}).get("Get", {}).get("EmotionalContent", []) or []
        safety_data = safety_concerns.get("data", {}).get("Get", {}).get("SafetyConcerns", []) or []
        
        return {
            "conversation_id": conversation_id,
            "personal_information": personal_data,
            "incident_details": incident_data,
            "emotional_content": emotional_data,
            "safety_concerns": safety_data,
            "extraction_summary": {
                "total_extractions": len(personal_data) + len(incident_data) + len(emotional_data) + len(safety_data),
                "last_extraction": max([
                    max([item.get("extraction_timestamp", "") for item in personal_data], default=""),
                    max([item.get("extraction_timestamp", "") for item in incident_data], default=""),
                    max([item.get("extraction_timestamp", "") for item in emotional_data], default=""),
                    max([item.get("extraction_timestamp", "") for item in safety_data], default="")
                ], default="")
            }
        }
        
    except Exception as e:
        logger.error(f"Failed to retrieve extracted information: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to retrieve extracted information: {str(e)}")

@app.get("/conversation/{conversation_id}/report")
async def generate_report(conversation_id: str):
    """Generate a final report from the conversation"""
    conversation = ACTIVE_CONVERSATIONS.get(conversation_id)
    if not conversation:
        raise HTTPException(status_code=404, detail="Conversation not found")
    
    # Get extracted information for the report
    try:
        extracted_info_response = await get_extracted_information(conversation_id)
    except:
        extracted_info_response = {"personal_information": [], "incident_details": [], "emotional_content": [], "safety_concerns": []}
    
    # Generate comprehensive report
    report = {
        "report_id": str(uuid.uuid4()),
        "conversation_id": conversation_id,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "answers": conversation["answers"],
        "completed_fields": conversation["completed_fields"],
        "safety_concerns": conversation["safety_alerts"],
        "emotion_summary": conversation["emotion_history"],
        "anonymity_preference": conversation["anonymity_preference"],
        "extracted_information": extracted_info_response
    }
    
    return report

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
