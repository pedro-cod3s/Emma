# db/schema.py
from .client import connect

client = connect()

# Drop old schema (dev only)
for name in ["Answer", "Utterance", "Conversation", "FormField", "Form", "SafetyAlert", "Report", 
             "PersonalInformation", "IncidentDetails", "EmotionalContent", "SafetyConcerns"]:
    try:
        client.schema.delete_class(name)
    except Exception:
        pass

# Create Form class
form_class = {
    "class": "Form",
    "description": "Form configuration for harassment reporting",
    "vectorizer": "text2vec-openai",
    "moduleConfig": {
        "text2vec-openai": {
            "model": "ada",
            "modelVersion": "002",
            "type": "text"
        }
    },
    "properties": [
        {
            "name": "name",
            "dataType": ["text"],
            "description": "Form name"
        },
        {
            "name": "description", 
            "dataType": ["text"],
            "description": "Form description"
        },
        {
            "name": "version",
            "dataType": ["text"],
            "description": "Form version"
        },
        {
            "name": "safety_keywords",
            "dataType": ["text[]"],
            "description": "Safety keywords for crisis detection"
        },
        {
            "name": "escalation_triggers",
            "dataType": ["text[]"],
            "description": "Escalation trigger keywords"
        }
    ]
}

# Create FormField class
form_field_class = {
    "class": "FormField",
    "description": "Individual form fields",
    "vectorizer": "text2vec-openai",
    "moduleConfig": {
        "text2vec-openai": {
            "model": "ada",
            "modelVersion": "002",
            "type": "text"
        }
    },
    "properties": [
        {
            "name": "key",
            "dataType": ["text"],
            "description": "Field key"
        },
        {
            "name": "label",
            "dataType": ["text"],
            "description": "Field label"
        },
        {
            "name": "type",
            "dataType": ["text"],
            "description": "Field type"
        },
        {
            "name": "required",
            "dataType": ["boolean"],
            "description": "Is field required"
        },
        {
            "name": "sensitive",
            "dataType": ["boolean"],
            "description": "Is field sensitive"
        },
        {
            "name": "category",
            "dataType": ["text"],
            "description": "Field category"
        },
        {
            "name": "options",
            "dataType": ["text[]"],
            "description": "Field options"
        },
        {
            "name": "ofForm",
            "dataType": ["Form"],
            "description": "Reference to parent form"
        }
    ]
}

# Create Conversation class
conversation_class = {
    "class": "Conversation",
    "description": "Conversation sessions",
    "vectorizer": "text2vec-openai",
    "moduleConfig": {
        "text2vec-openai": {
            "model": "ada",
            "modelVersion": "002",
            "type": "text"
        }
    },
    "properties": [
        {
            "name": "user_id",
            "dataType": ["text"],
            "description": "User identifier"
        },
        {
            "name": "status",
            "dataType": ["text"],
            "description": "Conversation status",
            "indexInverted": True
        },
        {
            "name": "safety_flag",
            "dataType": ["text"],
            "description": "Safety flag level",
            "indexInverted": True
        },
        {
            "name": "anonymity_preference",
            "dataType": ["boolean"],
            "description": "User anonymity preference"
        },
        {
            "name": "escalation_level",
            "dataType": ["text"],
            "description": "Escalation level",
            "indexInverted": True
        },
        {
            "name": "start_time",
            "dataType": ["date"],
            "description": "Conversation start time"
        },
        {
            "name": "end_time",
            "dataType": ["date"],
            "description": "Conversation end time"
        },
        {
            "name": "language",
            "dataType": ["text"],
            "description": "Conversation language"
        },
        {
            "name": "audio_enabled",
            "dataType": ["boolean"],
            "description": "Audio enabled flag"
        },
        {
            "name": "form",
            "dataType": ["Form"],
            "description": "Reference to form"
        }
    ]
}

# Create Utterance class
utterance_class = {
    "class": "Utterance",
    "description": "Individual utterances in conversations",
    "vectorizer": "text2vec-openai",
    "moduleConfig": {
        "text2vec-openai": {
            "model": "ada",
            "modelVersion": "002",
            "type": "text"
        }
    },
    "properties": [
        {
            "name": "role",
            "dataType": ["text"],
            "description": "Speaker role (user/assistant)"
        },
        {
            "name": "text",
            "dataType": ["text"],
            "description": "Utterance text"
        },
        {
            "name": "audio_file_path",
            "dataType": ["text"],
            "description": "Audio file path"
        },
        {
            "name": "summary",
            "dataType": ["text"],
            "description": "Utterance summary"
        },
        {
            "name": "emotion_text",
            "dataType": ["text"],
            "description": "Detected emotion",
            "indexInverted": True
        },
        {
            "name": "emotion_score",
            "dataType": ["number"],
            "description": "Emotion intensity score"
        },
        {
            "name": "red_flags",
            "dataType": ["text[]"],
            "description": "Red flags detected",
            "indexInverted": True
        },
        {
            "name": "safety_concerns",
            "dataType": ["text[]"],
            "description": "Safety concerns",
            "indexInverted": True
        },
        {
            "name": "missing_after_turn",
            "dataType": ["text[]"],
            "description": "Missing information after turn",
            "indexInverted": True
        },
        {
            "name": "confidence_score",
            "dataType": ["number"],
            "description": "Confidence score"
        },
        {
            "name": "timestamp",
            "dataType": ["date"],
            "description": "Utterance timestamp"
        },
        {
            "name": "conversation",
            "dataType": ["Conversation"],
            "description": "Reference to conversation"
        },
        {
            "name": "field",
            "dataType": ["FormField"],
            "description": "Reference to form field"
        }
    ]
}

# Create Answer class
answer_class = {
    "class": "Answer",
    "description": "Form field answers",
    "vectorizer": "text2vec-openai",
    "moduleConfig": {
        "text2vec-openai": {
            "model": "ada",
            "modelVersion": "002",
            "type": "text"
        }
    },
    "properties": [
        {
            "name": "field_key",
            "dataType": ["text"],
            "description": "Field key"
        },
        {
            "name": "value_text",
            "dataType": ["text"],
            "description": "Answer text"
        },
        {
            "name": "summary",
            "dataType": ["text"],
            "description": "Answer summary"
        },
        {
            "name": "confidence_score",
            "dataType": ["number"],
            "description": "Confidence score"
        },
        {
            "name": "extraction_method",
            "dataType": ["text"],
            "description": "Extraction method"
        },
        {
            "name": "is_complete",
            "dataType": ["boolean"],
            "description": "Is answer complete"
        },
        {
            "name": "requires_followup",
            "dataType": ["boolean"],
            "description": "Requires followup"
        },
        {
            "name": "conversation",
            "dataType": ["Conversation"],
            "description": "Reference to conversation"
        },
        {
            "name": "field",
            "dataType": ["FormField"],
            "description": "Reference to form field"
        },
    ]
}

# Create SafetyAlert class
safety_alert_class = {
    "class": "SafetyAlert",
    "description": "Safety alerts for crisis detection",
    "vectorizer": "text2vec-openai",
    "moduleConfig": {
        "text2vec-openai": {
            "model": "ada",
            "modelVersion": "002",
            "type": "text"
        }
    },
    "properties": [
        {
            "name": "alert_type",
            "dataType": ["text"],
            "description": "Type of alert",
            "indexInverted": True
        },
        {
            "name": "severity",
            "dataType": ["text"],
            "description": "Alert severity",
            "indexInverted": True
        },
        {
            "name": "description",
            "dataType": ["text"],
            "description": "Alert description"
        },
        {
            "name": "triggered_by",
            "dataType": ["text"],
            "description": "What triggered the alert"
        },
        {
            "name": "status",
            "dataType": ["text"],
            "description": "Alert status",
            "indexInverted": True
        },
        {
            "name": "escalated",
            "dataType": ["boolean"],
            "description": "Has alert been escalated"
        },
        {
            "name": "timestamp",
            "dataType": ["date"],
            "description": "Alert timestamp"
        },
        {
            "name": "conversation",
            "dataType": ["Conversation"],
            "description": "Reference to conversation"
        },
    ]
}

# Create Report class
report_class = {
    "class": "Report",
    "description": "Final harassment reports",
    "vectorizer": "text2vec-openai",
    "moduleConfig": {
        "text2vec-openai": {
            "model": "ada",
            "modelVersion": "002",
            "type": "text"
        }
    },
    "properties": [
        {
            "name": "report_id",
            "dataType": ["text"],
            "description": "Report identifier"
        },
        {
            "name": "status",
            "dataType": ["text"],
            "description": "Report status",
            "indexInverted": True
        },
        {
            "name": "priority",
            "dataType": ["text"],
            "description": "Report priority",
            "indexInverted": True
        },
        {
            "name": "summary",
            "dataType": ["text"],
            "description": "Report summary"
        },
        {
            "name": "completed_fields",
            "dataType": ["text[]"],
            "description": "Completed form fields"
        },
        {
            "name": "missing_fields",
            "dataType": ["text[]"],
            "description": "Missing form fields"
        },
        {
            "name": "safety_concerns",
            "dataType": ["text[]"],
            "description": "Safety concerns"
        },
        {
            "name": "created_at",
            "dataType": ["date"],
            "description": "Report creation time"
        },
        {
            "name": "updated_at",
            "dataType": ["date"],
            "description": "Report update time"
        },
        {
            "name": "conversation",
            "dataType": ["Conversation"],
            "description": "Reference to conversation"
        },
        {
            "name": "form",
            "dataType": ["Form"],
            "description": "Reference to form"
        }
    ]
}

# Create PersonalInformation class
personal_information_class = {
    "class": "PersonalInformation",
    "description": "Extracted personal information from conversations",
    "vectorizer": "text2vec-openai",
    "moduleConfig": {
        "text2vec-openai": {
            "model": "ada",
            "modelVersion": "002",
            "type": "text"
        }
    },
    "properties": [
        {
            "name": "names",
            "dataType": ["text[]"],
            "description": "Extracted names"
        },
        {
            "name": "emails",
            "dataType": ["text[]"],
            "description": "Extracted email addresses"
        },
        {
            "name": "departments",
            "dataType": ["text[]"],
            "description": "Extracted departments or teams"
        },
        {
            "name": "phone_numbers",
            "dataType": ["text[]"],
            "description": "Extracted phone numbers"
        },
        {
            "name": "addresses",
            "dataType": ["text[]"],
            "description": "Extracted addresses"
        },
        {
            "name": "job_titles",
            "dataType": ["text[]"],
            "description": "Extracted job titles"
        },
        {
            "name": "confidence_score",
            "dataType": ["number"],
            "description": "Extraction confidence score"
        },
        {
            "name": "extraction_timestamp",
            "dataType": ["date"],
            "description": "When information was extracted"
        },
        {
            "name": "raw_text",
            "dataType": ["text"],
            "description": "Original text that was processed"
        },
        {
            "name": "conversation",
            "dataType": ["Conversation"],
            "description": "Reference to conversation"
        }
    ]
}

# Create IncidentDetails class
incident_details_class = {
    "class": "IncidentDetails",
    "description": "Extracted incident details from conversations",
    "vectorizer": "text2vec-openai",
    "moduleConfig": {
        "text2vec-openai": {
            "model": "ada",
            "modelVersion": "002",
            "type": "text"
        }
    },
    "properties": [
        {
            "name": "dates",
            "dataType": ["text[]"],
            "description": "Extracted dates"
        },
        {
            "name": "times",
            "dataType": ["text[]"],
            "description": "Extracted times"
        },
        {
            "name": "locations",
            "dataType": ["text[]"],
            "description": "Extracted locations"
        },
        {
            "name": "descriptions",
            "dataType": ["text[]"],
            "description": "Extracted incident descriptions"
        },
        {
            "name": "harassment_types",
            "dataType": ["text[]"],
            "description": "Extracted harassment types"
        },
        {
            "name": "harasser_names",
            "dataType": ["text[]"],
            "description": "Extracted harasser names"
        },
        {
            "name": "witness_names",
            "dataType": ["text[]"],
            "description": "Extracted witness names"
        },
        {
            "name": "specific_actions",
            "dataType": ["text[]"],
            "description": "Extracted specific actions"
        },
        {
            "name": "confidence_score",
            "dataType": ["number"],
            "description": "Extraction confidence score"
        },
        {
            "name": "extraction_timestamp",
            "dataType": ["date"],
            "description": "When information was extracted"
        },
        {
            "name": "raw_text",
            "dataType": ["text"],
            "description": "Original text that was processed"
        },
        {
            "name": "conversation",
            "dataType": ["Conversation"],
            "description": "Reference to conversation"
        }
    ]
}

# Create EmotionalContent class
emotional_content_class = {
    "class": "EmotionalContent",
    "description": "Extracted emotional content from conversations",
    "vectorizer": "text2vec-openai",
    "moduleConfig": {
        "text2vec-openai": {
            "model": "ada",
            "modelVersion": "002",
            "type": "text"
        }
    },
    "properties": [
        {
            "name": "emotions",
            "dataType": ["text[]"],
            "description": "Extracted emotions"
        },
        {
            "name": "intensity_scores",
            "dataType": ["number[]"],
            "description": "Emotion intensity scores"
        },
        {
            "name": "emotional_phrases",
            "dataType": ["text[]"],
            "description": "Extracted emotional phrases"
        },
        {
            "name": "distress_indicators",
            "dataType": ["text[]"],
            "description": "Distress indicators"
        },
        {
            "name": "coping_mechanisms",
            "dataType": ["text[]"],
            "description": "Coping mechanisms mentioned"
        },
        {
            "name": "confidence_score",
            "dataType": ["number"],
            "description": "Extraction confidence score"
        },
        {
            "name": "extraction_timestamp",
            "dataType": ["date"],
            "description": "When information was extracted"
        },
        {
            "name": "raw_text",
            "dataType": ["text"],
            "description": "Original text that was processed"
        },
        {
            "name": "conversation",
            "dataType": ["Conversation"],
            "description": "Reference to conversation"
        }
    ]
}

# Create SafetyConcerns class (different from SafetyAlert)
safety_concerns_class = {
    "class": "SafetyConcerns",
    "description": "Extracted safety concerns from conversations",
    "vectorizer": "text2vec-openai",
    "moduleConfig": {
        "text2vec-openai": {
            "model": "ada",
            "modelVersion": "002",
            "type": "text"
        }
    },
    "properties": [
        {
            "name": "immediate_threats",
            "dataType": ["text[]"],
            "description": "Immediate threats mentioned"
        },
        {
            "name": "self_harm_indicators",
            "dataType": ["text[]"],
            "description": "Self-harm indicators"
        },
        {
            "name": "violence_mentions",
            "dataType": ["text[]"],
            "description": "Violence-related mentions"
        },
        {
            "name": "crisis_keywords",
            "dataType": ["text[]"],
            "description": "Crisis-related keywords"
        },
        {
            "name": "escalation_triggers",
            "dataType": ["text[]"],
            "description": "Escalation trigger phrases"
        },
        {
            "name": "confidence_score",
            "dataType": ["number"],
            "description": "Extraction confidence score"
        },
        {
            "name": "extraction_timestamp",
            "dataType": ["date"],
            "description": "When information was extracted"
        },
        {
            "name": "raw_text",
            "dataType": ["text"],
            "description": "Original text that was processed"
        },
        {
            "name": "conversation",
            "dataType": ["Conversation"],
            "description": "Reference to conversation"
        }
    ]
}

# Create all classes
classes = [form_class, form_field_class, conversation_class, utterance_class, answer_class, safety_alert_class, report_class,
           personal_information_class, incident_details_class, emotional_content_class, safety_concerns_class]

for class_def in classes:
    try:
        client.schema.create_class(class_def)
        print(f"Created class: {class_def['class']}")
    except Exception as e:
        print(f"Error creating class {class_def['class']}: {e}")

print("Schema creation completed!")
