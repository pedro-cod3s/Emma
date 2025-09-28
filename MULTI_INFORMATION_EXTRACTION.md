# Multi-Information Extraction System

## Overview

The AI Harassment Reporting System now includes a sophisticated multi-information extraction system that can identify and classify different types of information from user responses into structured JSON data. This system uses AI-powered extraction to automatically categorize and store information in appropriate database classes.

## Features

### 1. **Multi-Type Information Extraction**
- **Personal Information**: Names, emails, departments, phone numbers, addresses, job titles
- **Incident Details**: Dates, times, locations, descriptions, harassment types, harasser names, witness names, specific actions
- **Emotional Content**: Emotions, intensity scores, emotional phrases, distress indicators, coping mechanisms
- **Safety Concerns**: Immediate threats, self-harm indicators, violence mentions, crisis keywords, escalation triggers

### 2. **Intelligent Field Completion**
- Automatically maps extracted information to form fields
- Uses structured data instead of raw text for better accuracy
- Provides confidence scores for each extraction type

### 3. **Structured Data Storage**
- Stores extracted information in separate database classes
- Maintains relationships between conversations and extracted data
- Tracks extraction timestamps and confidence scores

## Database Schema

### New Classes Added

#### PersonalInformation
```json
{
  "names": ["string"],
  "emails": ["string"],
  "departments": ["string"],
  "phone_numbers": ["string"],
  "addresses": ["string"],
  "job_titles": ["string"],
  "confidence_score": "number",
  "extraction_timestamp": "date",
  "raw_text": "string"
}
```

#### IncidentDetails
```json
{
  "dates": ["string"],
  "times": ["string"],
  "locations": ["string"],
  "descriptions": ["string"],
  "harassment_types": ["string"],
  "harasser_names": ["string"],
  "witness_names": ["string"],
  "specific_actions": ["string"],
  "confidence_score": "number",
  "extraction_timestamp": "date",
  "raw_text": "string"
}
```

#### EmotionalContent
```json
{
  "emotions": ["string"],
  "intensity_scores": ["number"],
  "emotional_phrases": ["string"],
  "distress_indicators": ["string"],
  "coping_mechanisms": ["string"],
  "confidence_score": "number",
  "extraction_timestamp": "date",
  "raw_text": "string"
}
```

#### SafetyConcerns
```json
{
  "immediate_threats": ["string"],
  "self_harm_indicators": ["string"],
  "violence_mentions": ["string"],
  "crisis_keywords": ["string"],
  "escalation_triggers": ["string"],
  "confidence_score": "number",
  "extraction_timestamp": "date",
  "raw_text": "string"
}
```

## API Endpoints

### New Endpoints

#### GET `/conversation/{conversation_id}/extracted-information`
Retrieves all extracted information for a conversation.

**Response:**
```json
{
  "conversation_id": "string",
  "personal_information": [...],
  "incident_details": [...],
  "emotional_content": [...],
  "safety_concerns": [...],
  "extraction_summary": {
    "total_extractions": "number",
    "last_extraction": "date"
  }
}
```

### Updated Endpoints

#### POST `/message`
Now includes extraction information in the response:

```json
{
  "conversation_id": "string",
  "assistant_message": "string",
  "status": "string",
  "safety_alert": {...},
  "progress": {
    "current_field": "string",
    "total_fields": "number",
    "completed": "number",
    "field_complete": "boolean",
    "extracted_information": {
      "personal_info_found": "boolean",
      "incident_details_found": "boolean",
      "emotional_content_found": "boolean",
      "safety_concerns_found": "boolean",
      "confidence_scores": {...},
      "stored_info_ids": {...}
    }
  }
}
```

#### GET `/conversation/{conversation_id}/report`
Now includes extracted information in the final report.

## How It Works

### 1. **Message Processing Flow**
1. User sends a message
2. System analyzes emotion and safety concerns (existing)
3. **NEW**: Multi-information extraction is performed
4. **NEW**: Extracted information is stored in database
5. **NEW**: Field completion uses extracted data intelligently
6. AI generates response based on extracted information

### 2. **Extraction Process**
1. **Personal Information Extraction**: Uses AI to identify names, emails, departments, etc.
2. **Incident Details Extraction**: Identifies dates, locations, harassment types, etc.
3. **Emotional Content Extraction**: Analyzes emotions, distress indicators, coping mechanisms
4. **Safety Concerns Extraction**: Detects threats, self-harm indicators, crisis keywords

### 3. **Intelligent Field Mapping**
The system maps extracted information to form fields:
- `reporter_name` → `personal_info.names`
- `reporter_email` → `personal_info.emails`
- `incident_date` → `incident_details.dates`
- `incident_location` → `incident_details.locations`
- `harassment_type` → `incident_details.harassment_types`
- And more...

## Usage Examples

### Example 1: Personal Information Extraction
**User Input:**
```
"Hi, I'm Sarah Johnson from the Marketing department. My email is sarah.johnson@company.com and I work as a Senior Marketing Manager."
```

**Extracted Information:**
```json
{
  "personal_info": {
    "names": ["Sarah Johnson"],
    "emails": ["sarah.johnson@company.com"],
    "departments": ["Marketing"],
    "job_titles": ["Senior Marketing Manager"]
  }
}
```

### Example 2: Incident Details Extraction
**User Input:**
```
"The incident occurred on March 15th, 2024 around 3:00 PM in the main conference room. My supervisor John Smith has been making inappropriate comments about my appearance. This is clearly sexual harassment."
```

**Extracted Information:**
```json
{
  "incident_details": {
    "dates": ["March 15th, 2024"],
    "times": ["3:00 PM"],
    "locations": ["main conference room"],
    "harasser_names": ["John Smith"],
    "harassment_types": ["sexual harassment"],
    "descriptions": ["making inappropriate comments about my appearance"]
  }
}
```

### Example 3: Emotional Content Extraction
**User Input:**
```
"I'm really scared and frustrated about this situation. I've been having trouble sleeping and I feel anxious every time I have to go to work."
```

**Extracted Information:**
```json
{
  "emotional_content": {
    "emotions": ["scared", "frustrated", "anxious"],
    "intensity_scores": [0.8, 0.7, 0.9],
    "distress_indicators": ["trouble sleeping", "anxious every time I have to go to work"]
  }
}
```

## Testing

Run the test script to verify the system works correctly:

```bash
python test_extraction.py
```

This will:
1. Start a conversation
2. Send test messages with different types of information
3. Verify extraction and classification
4. Display all extracted information
5. Generate a comprehensive report

## Benefits

### 1. **Improved Data Quality**
- Structured data instead of free-form text
- Consistent formatting and classification
- Better searchability and analysis

### 2. **Enhanced User Experience**
- More intelligent field completion
- Better understanding of user responses
- More accurate form filling

### 3. **Better Reporting**
- Comprehensive data extraction
- Structured information for analysis
- Improved report generation

### 4. **Advanced Analytics**
- Emotion tracking over time
- Safety concern monitoring
- Incident pattern analysis

## Configuration

The extraction system uses OpenAI's GPT models for information extraction. Configuration is handled through the existing `key.env` file:

```env
OPENAI_API_KEY=your_openai_api_key_here
OPENAI_MODEL=gpt-4o
```

## Error Handling

The system includes comprehensive error handling:
- Graceful fallback if extraction fails
- Confidence scoring for extracted information
- Detailed logging for debugging
- Fallback to raw text if no extraction is possible

## Future Enhancements

Potential improvements for the system:
1. **Custom extraction models** for specific domains
2. **Real-time extraction** during conversation
3. **Extraction confidence thresholds** for quality control
4. **Custom field mapping** for different form types
5. **Extraction analytics** and reporting dashboard
