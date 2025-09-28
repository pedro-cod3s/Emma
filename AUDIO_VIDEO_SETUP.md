# 🎤📹 Audio/Video Enhanced Harassment Report Assistant

## Overview
This enhanced version of the harassment reporting system integrates Beyond Presence API to provide audio and video output instead of just text responses. Users can interact with an AI avatar that speaks and shows facial expressions.

## Features
- ✅ **AI Avatar Video**: Real-time video generation with lip-sync
- ✅ **Text-to-Speech Audio**: Natural voice responses
- ✅ **Interactive Interface**: Video player with audio controls
- ✅ **Fallback Support**: Works even if Beyond Presence API is unavailable
- ✅ **Professional UI**: Enhanced interface with video display area

## Setup Instructions

### 1. Get Beyond Presence API Key
1. Visit [Beyond Presence](https://bey.dev) and sign up for an account
2. Navigate to your API dashboard
3. Generate a new API key
4. Copy the API key

### 2. Configure API Key
1. Open `key.env` file
2. Replace `your_beyond_presence_api_key_here` with your actual API key:
   ```
   BEYOND_PRESENCE_API_KEY=your_actual_api_key_here
   ```

### 3. Install Dependencies
```bash
pip install requests
```

### 4. Start the Audio/Video App
```bash
python web_instant_app_av.py
```

### 5. Access the App
Open your browser and go to: `http://localhost:8008`

## API Endpoints

### Beyond Presence Integration
- **Authentication**: `GET https://api.bey.dev/latest/auth/verify`
- **Get Avatars**: `GET https://api.bey.dev/latest/avatar`
- **Generate Video**: `POST https://api.bey.dev/latest/avatar/generate`

### App Endpoints
- **Start Conversation**: `POST /api/start`
- **Send Message**: `POST /api/message`
- **Generate Report**: `GET /api/conversation/{id}/report`

## How It Works

### 1. Conversation Flow
1. User starts conversation → AI avatar greets them
2. User types message → AI processes and responds with video/audio
3. System collects information through natural conversation
4. When user requests report → AI generates comprehensive HR email with video summary

### 2. Audio/Video Generation
- **Text Input**: User message or AI response
- **Beyond Presence API**: Converts text to video with avatar lip-sync
- **Video Output**: MP4 video with synchronized audio
- **Audio Output**: Separate audio file for playback controls

### 3. Fallback System
- If Beyond Presence API is unavailable, app falls back to text-only mode
- Error handling ensures app continues working
- Graceful degradation maintains functionality

## File Structure
```
├── web_instant_app_av.py          # Main audio/video app
├── templates/
│   └── index_av.html              # Enhanced HTML template
├── static/
│   ├── styles_av.css              # Audio/video styles
│   └── script_av.js               # Audio/video JavaScript
├── key.env                        # API keys configuration
└── test_av_integration.py         # Integration test script
```

## Testing

### Test Beyond Presence Integration
```bash
python test_av_integration.py
```

### Test App Functionality
1. Start the app: `python web_instant_app_av.py`
2. Open browser: `http://localhost:8008`
3. Start conversation and test audio/video output

## Troubleshooting

### Common Issues

1. **"Failed to get avatars" Error**
   - Check your Beyond Presence API key
   - Verify API key is correctly set in `key.env`
   - Test API key with authentication endpoint

2. **No Video/Audio Generated**
   - Check internet connection
   - Verify Beyond Presence API is accessible
   - Check browser console for errors

3. **Video Not Playing**
   - Ensure browser supports MP4 video
   - Check video URL is accessible
   - Try refreshing the page

### Debug Steps
1. Run test script: `python test_av_integration.py`
2. Check app logs for error messages
3. Verify API key authentication
4. Test with simple text input

## Customization

### Avatar Selection
Modify `generate_audio_video()` function to:
- Choose specific avatar from available list
- Customize voice settings
- Adjust video quality/format

### UI Customization
- Modify `templates/index_av.html` for layout changes
- Update `static/styles_av.css` for styling
- Enhance `static/script_av.js` for functionality

## Production Deployment

### Environment Variables
Set production environment variables:
```bash
export BEYOND_PRESENCE_API_KEY="your_production_key"
export OPENAI_API_KEY="your_openai_key"
```

### Security Considerations
- Never commit API keys to version control
- Use environment variables in production
- Implement rate limiting for API calls
- Add authentication for production use

## Support

For issues with:
- **Beyond Presence API**: Contact Beyond Presence support
- **App Integration**: Check this documentation
- **General Issues**: Review troubleshooting section

## Next Steps

1. Set up your Beyond Presence API key
2. Test the integration
3. Customize the avatar and voice settings
4. Deploy to production environment

The app is designed to work seamlessly with or without Beyond Presence, ensuring a smooth user experience regardless of API availability.
