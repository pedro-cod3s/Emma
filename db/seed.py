# db/seed.py
import sys, json
from .client import connect

def seed_harassment_form():
    """Seed the database with the comprehensive harassment form"""
    client = connect()
    
    try:
        # Use v3 API
        forms = client.data_object
        fields = client.data_object

        # Load the harassment form
        import os
        data_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "harassment_form.json")
        with open(data_path, "r", encoding="utf-8") as f:
            data = json.load(f)

        # Insert form with enhanced properties
        form_data = {
            "name": data["name"],
            "description": data.get("description", ""),
            "version": data.get("version", "1.0"),
            "safety_keywords": data.get("safety_keywords", []),
            "escalation_triggers": data.get("escalation_triggers", [])
        }
        
        form_id = forms.create(form_data, "Form")
        print(f"Inserted form: {data['name']}")

        # Insert fields with enhanced properties
        for field in data["fields"]:
            field_data = {
                "key": field["key"],
                "label": field["label"],
                "type": field.get("type", "text"),
                "required": field.get("required", False),
                "sensitive": field.get("sensitive", False),
                "category": field.get("category", "general"),
                "options": field.get("options", [])
            }
            
            field_id = fields.create(field_data, "FormField")
            # Add reference after creation
            client.data_object.reference.add(
                from_uuid=field_id,
                from_property_name="ofForm",
                to_uuid=form_id,
                from_class_name="FormField",
                to_class_name="Form"
            )
        
        print(f"Inserted {len(data['fields'])} fields.")
        print(f"Form ID: {form_id}")
        
        return form_id
        
    except Exception as e:
        print(f"Error seeding form: {e}")
        return None
    finally:
        pass  # Weaviate v3 client doesn't have close method

def seed_sample_data():
    """Seed with sample harassment report data for testing"""
    client = connect()
    
    try:
        # Create a sample conversation
        conversations = client.data_object
        utterances = client.data_object
        
        # Sample conversation
        conv_data = {
            "user_id": "sample_user",
            "status": "completed",
            "safety_flag": "none",
            "anonymity_preference": True,
            "escalation_level": "none",
            "start_time": "2024-01-15T10:00:00Z",
            "end_time": "2024-01-15T10:30:00Z",
            "language": "en",
            "audio_enabled": False
        }
        
        conv_id = conversations.create(conv_data, "Conversation")
        print(f"Created sample conversation: {conv_id}")
        
        # Sample utterances
        sample_utterances = [
            {
                "role": "assistant",
                "text": "Hello, I'm Ana. I'm here to help you file a harassment report. I want you to know that everything you share with me is confidential and will be handled with care. Can you tell me what happened?",
                "emotion_text": "empathetic",
                "emotion_score": 0.8,
                "confidence_score": 0.9
            },
            {
                "role": "user", 
                "text": "My supervisor has been making inappropriate comments about my appearance and touching me inappropriately during meetings.",
                "emotion_text": "distressed",
                "emotion_score": 0.7,
                "safety_concerns": ["inappropriate_touching"],
                "confidence_score": 0.8
            },
            {
                "role": "assistant",
                "text": "I'm so sorry you're experiencing this. That sounds very difficult and inappropriate. You're very brave for coming forward. Can you tell me when this started happening?",
                "emotion_text": "empathetic",
                "emotion_score": 0.9,
                "confidence_score": 0.9
            }
        ]
        
        for utterance_data in sample_utterances:
            utterance_data["timestamp"] = "2024-01-15T10:00:00Z"
            utterance_id = utterances.create(utterance_data, "Utterance")
            # Add reference after creation
            client.data_object.reference.add(
                from_uuid=utterance_id,
                from_property_name="conversation",
                to_uuid=conv_id,
                from_class_name="Utterance",
                to_class_name="Conversation"
            )
        
        print(f"Created {len(sample_utterances)} sample utterances")
        
    except Exception as e:
        print(f"Error creating sample data: {e}")
    finally:
        pass  # Weaviate v3 client doesn't have close method

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "sample":
        seed_sample_data()
    else:
        seed_harassment_form()
