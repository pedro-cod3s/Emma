# AI-Powered Harassment Reporting System

A sophisticated conversational AI system that helps users file harassment reports with empathy and safety features. The system uses OpenAI's GPT models to provide empathetic, trauma-informed assistance while collecting comprehensive information for harassment reports.

## Features

- **Empathetic AI Assistant**: Uses advanced prompting to provide compassionate, non-judgmental support
- **Safety Detection**: Automatically detects safety concerns and crisis situations
- **Emotion Analysis**: Analyzes user emotional state to provide appropriate responses
- **Comprehensive Form Collection**: Systematically collects all required information for harassment reports
- **Database Integration**: Uses Weaviate vector database for storing conversations and reports
- **Anonymity Support**: Respects user privacy preferences
- **Crisis Intervention**: Provides appropriate resources and escalation when needed

## Project Structure

```
Hackathon/
├── app.py                 # Main FastAPI application
├── requirements.txt       # Python dependencies
├── key.env               # Environment variables (API keys)
├── data/
│   └── harassment_form.json  # Form configuration
├── db/
│   ├── __init__.py
│   ├── client.py         # Database connection
│   ├── schema.py         # Database schema definition
│   └── seed.py          # Database seeding
└── README.md
```

## Setup Instructions

### 1. Prerequisites

- Python 3.8 or higher
- OpenAI API key
- Weaviate Cloud instance (or local Weaviate)

### 2. Installation

1. Clone or download this repository
2. Navigate to the project directory:
   ```bash
   cd Hackathon
   ```

3. Create a virtual environment:
   ```bash
   python -m venv venv
   ```

4. Activate the virtual environment:
   - Windows: `venv\Scripts\activate`
   - macOS/Linux: `source venv/bin/activate`

5. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

### 3. Environment Configuration

1. Copy the `key.env` file and update it with your API keys:
   ```env
   OPENAI_API_KEY=your_openai_api_key_here
   WEAVIATE_URL=your_weaviate_url_here
   WEAVIATE_API_KEY=your_weaviate_api_key_here
   ```

2. Update the `OPENAI_MODEL` in `app.py` if needed (default: gpt-4o)

### 4. Database Setup

1. Run the schema creation:
   ```bash
   python -m db.schema
   ```

2. Seed the database with the harassment form:
   ```bash
   python -m db.seed
   ```

### 5. Run the Application

```bash
python app.py
```

The API will be available at `http://localhost:8000`

## API Endpoints

### Start a Conversation
```http
POST /start
Content-Type: application/json

{
  "user_id": "optional_user_id",
  "language": "en",
  "audio_enabled": false,
  "anonymity_preference": true
}
```

### Send a Message
```http
POST /message
Content-Type: application/json

{
  "conversation_id": "conversation_id_here",
  "text": "Your message here"
}
```

### Get Conversation Status
```http
GET /conversation/{conversation_id}/status
```

### Generate Final Report
```http
GET /conversation/{conversation_id}/report
```

## API Documentation

Once the server is running, visit `http://localhost:8000/docs` for interactive API documentation.

## Safety Features

- **Crisis Detection**: Automatically detects mentions of self-harm, violence, or immediate threats
- **Safety Alerts**: Creates alerts for HR teams when safety concerns are detected
- **Emotion Tracking**: Monitors user emotional state throughout the conversation
- **Escalation Support**: Provides appropriate crisis resources when needed

## Development Notes

- The system uses Weaviate v4 API for vector storage
- OpenAI GPT-4o is used as the primary model with GPT-4o-mini as fallback
- All conversations are stored with full audit trails
- The system is designed to be trauma-informed and empathetic

## Security Considerations

- API keys should be kept secure and not committed to version control
- Consider implementing proper authentication for production use
- Review and update safety keywords and escalation triggers as needed
- Ensure compliance with data protection regulations (GDPR, etc.)

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## License

This project is for educational and research purposes. Please ensure compliance with all applicable laws and regulations when using this system.
