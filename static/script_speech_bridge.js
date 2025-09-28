// Beyond Presence Speech Bridge - Speech Recognition + Communication Frontend
class BeyondPresenceSpeechBridgeApp {
    constructor() {
        this.conversationId = null;
        this.isLoading = false;
        this.speechSynthesis = window.speechSynthesis;
        this.speechRecognition = null;
        this.isListening = false;
        this.currentUtterance = null;
        this.isSpeaking = false;
        this.beyondPresenceIframe = null;
        this.initializeEventListeners();
        this.initializeSpeechRecognition();
        this.startConversation();
    }

    initializeEventListeners() {
        const messageInput = document.getElementById('message-input');
        const sendButton = document.getElementById('send-button');
        const generateReportButton = document.getElementById('generate-report');
        const startSpeechButton = document.getElementById('start-speech');
        const stopSpeechButton = document.getElementById('stop-speech');
        const modal = document.getElementById('report-modal');
        const closeButton = document.querySelector('.close');

        // Send message on Enter key
        messageInput.addEventListener('keypress', (e) => {
            if (e.key === 'Enter' && !this.isLoading) {
                this.sendMessage();
            }
        });

        // Send button click
        sendButton.addEventListener('click', () => {
            if (!this.isLoading) {
                this.sendMessage();
            }
        });

        // Generate report button
        generateReportButton.addEventListener('click', () => {
            this.generateReport();
        });

        // Speech recognition buttons
        startSpeechButton.addEventListener('click', () => {
            this.startSpeechRecognition();
        });

        stopSpeechButton.addEventListener('click', () => {
            this.stopSpeechRecognition();
        });

        // Modal close
        closeButton.addEventListener('click', () => {
            modal.style.display = 'none';
        });

        // Close modal when clicking outside
        window.addEventListener('click', (e) => {
            if (e.target === modal) {
                modal.style.display = 'none';
            }
        });

        // Speech synthesis events
        this.speechSynthesis.addEventListener('start', () => {
            this.setSpeakingState(true);
        });

        this.speechSynthesis.addEventListener('end', () => {
            this.setSpeakingState(false);
        });

        this.speechSynthesis.addEventListener('error', () => {
            this.setSpeakingState(false);
        });

        // Initialize Beyond Presence iframe reference
        this.beyondPresenceIframe = document.querySelector('#agent-container iframe');
    }

    initializeSpeechRecognition() {
        // Check if speech recognition is supported
        if ('webkitSpeechRecognition' in window || 'SpeechRecognition' in window) {
            const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
            this.speechRecognition = new SpeechRecognition();
            this.speechRecognition.continuous = false;
            this.speechRecognition.interimResults = true;
            this.speechRecognition.lang = 'en-US';

            this.speechRecognition.onstart = () => {
                this.setListeningState(true);
                this.updateSpeechStatus('Listening... Speak now');
            };

            this.speechRecognition.onresult = (event) => {
                let finalTranscript = '';
                let interimTranscript = '';

                for (let i = event.resultIndex; i < event.results.length; i++) {
                    const transcript = event.results[i][0].transcript;
                    if (event.results[i].isFinal) {
                        finalTranscript += transcript;
                    } else {
                        interimTranscript += transcript;
                    }
                }

                // Show interim results
                if (interimTranscript) {
                    this.updateTranscriptionDisplay(interimTranscript, false);
                }

                // Process final results
                if (finalTranscript) {
                    this.updateTranscriptionDisplay(finalTranscript, true);
                    this.transcribeToInput(finalTranscript);
                    this.logSpeechTranscription(finalTranscript);
                }
            };

            this.speechRecognition.onend = () => {
                this.setListeningState(false);
                this.updateSpeechStatus('Click microphone to speak');
            };

            this.speechRecognition.onerror = (event) => {
                console.error('Speech recognition error:', event.error);
                this.setListeningState(false);
                this.updateSpeechStatus('Speech recognition error. Click microphone to try again');
            };
        } else {
            console.warn('Speech recognition not supported');
            document.getElementById('start-speech').style.display = 'none';
            this.updateSpeechStatus('Speech recognition not supported in this browser');
        }
    }

    async startConversation() {
        try {
            const response = await fetch('/api/start', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    user_id: 'user_' + Date.now()
                })
            });

            if (response.ok) {
                const data = await response.json();
                this.conversationId = data.conversation_id;
                console.log('Conversation started:', this.conversationId);
                
                // Add initial HR assistant message to chat
                this.addMessageToChat('assistant', data.hr_assistant_message);
                
                // Handle bridge data
                this.handleBridgeData(data.bridge_data);
                
                // Send to Beyond Presence for speaking
                this.sendToBeyondPresence("", data.hr_assistant_message);
            } else {
                console.error('Failed to start conversation');
                this.showError('Failed to start conversation. Please refresh the page.');
            }
        } catch (error) {
            console.error('Error starting conversation:', error);
            this.showError('Error starting conversation. Please check your connection.');
        }
    }

    startSpeechRecognition() {
        if (this.speechRecognition && !this.isListening) {
            this.speechRecognition.start();
        }
    }

    stopSpeechRecognition() {
        if (this.speechRecognition && this.isListening) {
            this.speechRecognition.stop();
        }
    }

    setListeningState(listening) {
        this.isListening = listening;
        const startButton = document.getElementById('start-speech');
        const stopButton = document.getElementById('stop-speech');
        const speechStatus = document.querySelector('.speech-status');
        
        if (listening) {
            startButton.style.display = 'none';
            stopButton.style.display = 'inline-block';
            speechStatus.classList.add('speech-listening');
        } else {
            startButton.style.display = 'inline-block';
            stopButton.style.display = 'none';
            speechStatus.classList.remove('speech-listening');
        }
    }

    updateTranscriptionDisplay(text, isFinal) {
        const transcriptionDisplay = document.getElementById('transcription-display');
        const transcriptionText = document.getElementById('transcription-text');
        
        transcriptionText.textContent = text;
        transcriptionDisplay.style.display = 'block';
        
        if (isFinal) {
            transcriptionDisplay.classList.add('speech-success');
            // Hide after 3 seconds
            setTimeout(() => {
                transcriptionDisplay.style.display = 'none';
                transcriptionDisplay.classList.remove('speech-success');
            }, 3000);
        }
    }

    transcribeToInput(transcribedText) {
        // Transcribe what Beyond Presence heard into the text input
        const messageInput = document.getElementById('message-input');
        messageInput.value = transcribedText;
        
        // Add visual feedback to chat
        this.addMessageToChat('transcription', `Beyond Presence heard: "${transcribedText}"`);
        
        // Auto-send the message after a short delay
        setTimeout(() => {
            if (messageInput.value.trim()) {
                this.sendMessage();
            }
        }, 1500);
    }

    async logSpeechTranscription(transcribedText) {
        try {
            const response = await fetch('/api/speech/transcription', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    conversation_id: this.conversationId,
                    transcribed_text: transcribedText,
                    confidence: 0.9, // Default confidence
                    timestamp: new Date().toISOString()
                })
            });

            if (response.ok) {
                console.log('Speech transcription logged successfully');
            }
        } catch (error) {
            console.error('Error logging speech transcription:', error);
        }
    }

    async sendMessage() {
        const messageInput = document.getElementById('message-input');
        const message = messageInput.value.trim();

        if (!message || this.isLoading) return;

        // Add user message to chat
        this.addMessageToChat('user', message);
        messageInput.value = '';

        // Add bridge message showing communication
        this.addMessageToChat('bridge', 'Beyond Presence is passing your message to the HR Assistant...');

        // Show loading
        this.setLoading(true);

        try {
            const response = await fetch('/api/message', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    conversation_id: this.conversationId,
                    text: message
                })
            });

            if (response.ok) {
                const data = await response.json();
                
                // Add HR assistant response to chat
                this.addMessageToChat('assistant', data.hr_assistant_message);
                
                // Handle bridge data
                this.handleBridgeData(data.bridge_data);
                
                // Send to Beyond Presence for speaking
                this.sendToBeyondPresence(message, data.hr_assistant_message);
                
                // Update collected information
                this.updateCollectedInfo(data.collected_info);
                
                // Show generate report button if we have enough info
                const requiredFields = ['name', 'email', 'incident'];
                const hasRequiredInfo = requiredFields.every(field => 
                    data.collected_info[field] && data.collected_info[field] !== 'null'
                );
                
                // Also check if AI is suggesting report generation
                const aiSuggestsReport = data.hr_assistant_message.toLowerCase().includes('report') || 
                                       data.hr_assistant_message.toLowerCase().includes('generate') ||
                                       data.hr_assistant_message.toLowerCase().includes('create');
                
                // Check if user explicitly requested report generation
                const userRequestedReport = message.toLowerCase().includes('generate report') || 
                                          message.toLowerCase().includes('create report') ||
                                          message.toLowerCase().includes('final report') ||
                                          message.toLowerCase().includes('i want the report') ||
                                          message.toLowerCase().includes('report now') ||
                                          message.toLowerCase().includes('yes');
                
                if (hasRequiredInfo || aiSuggestsReport || userRequestedReport) {
                    document.getElementById('generate-report').style.display = 'block';
                }
            } else {
                this.addMessageToChat('assistant', 'I apologize, but I encountered an error. Please try again.');
            }
        } catch (error) {
            console.error('Error sending message:', error);
            this.addMessageToChat('assistant', 'I apologize, but I encountered an error. Please try again.');
        } finally {
            this.setLoading(false);
        }
    }

    handleBridgeData(data) {
        if (data && data.type === 'speech_bridge_communication') {
            console.log('Speech bridge communication data:', data);
            this.updateSpeechStatus('Beyond Presence speech bridge is relaying messages');
        }
    }

    sendToBeyondPresence(userInput, hrResponse) {
        // Send communication data to Beyond Presence speech bridge
        if (this.beyondPresenceIframe && this.beyondPresenceIframe.contentWindow) {
            try {
                const bridgeData = {
                    type: 'speech_bridge_communication',
                    user_input: userInput,
                    hr_response: hrResponse,
                    conversation_id: this.conversationId,
                    timestamp: new Date().toISOString(),
                    role: 'speech_bridge'
                };
                
                this.beyondPresenceIframe.contentWindow.postMessage(bridgeData, 'https://bey.chat');
                console.log('Sent to Beyond Presence speech bridge:', bridgeData);
                
                // Visual feedback for bridge communication
                this.animateSpeechBridgeCommunication();
                
            } catch (error) {
                console.error('Error sending to Beyond Presence speech bridge:', error);
            }
        }
        
        // Send TTS data to Beyond Presence TTS iframe
        if (window.bpTTSUiframe && window.bpTTSUiframe.contentWindow) {
            try {
                // Try multiple TTS message formats that Beyond Presence might expect
                const ttsFormats = [
                    // Format 1: Direct speak command (most likely to work)
                    {
                        type: 'speak',
                        text: hrResponse,
                        voice: 'natural',
                        speed: 1.0,
                        pitch: 1.0,
                        volume: 0.8
                    },
                    // Format 2: TTS command with explicit settings
                    {
                        type: 'tts',
                        message: hrResponse,
                        voice_settings: {
                            voice: 'natural',
                            speed: 1.0,
                            pitch: 1.0,
                            volume: 0.8
                        }
                    },
                    // Format 3: Beyond Presence API format
                    {
                        type: 'beyond_presence_tts',
                        text_to_speak: hrResponse,
                        conversation_id: this.conversationId,
                        timestamp: new Date().toISOString(),
                        voice_settings: {
                            voice: 'natural',
                            speed: 1.0,
                            pitch: 1.0,
                            volume: 0.8
                        },
                        mode: 'tts_only',
                        disable_ai: true
                    },
                    // Format 4: Simple text (fallback)
                    hrResponse
                ];
                
                // Send all formats to ensure Beyond Presence receives the text
                ttsFormats.forEach((format, index) => {
                    setTimeout(() => {
                        window.bpTTSUiframe.contentWindow.postMessage(format, 'https://bey.chat');
                        console.log(`Sent TTS format ${index + 1} to Beyond Presence:`, format);
                    }, index * 100); // Stagger the messages
                });
                
                // Also try sending to the main Beyond Presence iframe
                if (this.beyondPresenceIframe && this.beyondPresenceIframe.contentWindow) {
                    setTimeout(() => {
                        this.beyondPresenceIframe.contentWindow.postMessage({
                            type: 'speak',
                            text: hrResponse,
                            voice: 'natural',
                            speed: 1.0,
                            pitch: 1.0,
                            volume: 0.8,
                            mode: 'tts_only',
                            disable_ai: true
                        }, 'https://bey.chat');
                        console.log('Sent TTS to main Beyond Presence iframe:', hrResponse);
                    }, 500);
                }
                
                // Try direct API call to Beyond Presence
                this.callBeyondPresenceAPI(hrResponse);
                
                // Visual feedback for TTS
                this.animateTTSCommunication();
                
                // Fallback: Use Web Speech API if Beyond Presence doesn't respond
                setTimeout(() => {
                    this.fallbackTTS(hrResponse);
                }, 2000);
                
            } catch (error) {
                console.error('Error sending TTS to Beyond Presence:', error);
                // Use fallback TTS immediately on error
                this.fallbackTTS(hrResponse);
            }
        } else {
            // No Beyond Presence TTS iframe, use fallback
            this.fallbackTTS(hrResponse);
        }
    }

    animateSpeechBridgeCommunication() {
        // Trigger visual feedback for speech bridge communication
        const agentContainer = document.getElementById('agent-container');
        agentContainer.classList.add('speech-bridge-active');
        
        // Remove the highlight after animation
        setTimeout(() => {
            agentContainer.classList.remove('speech-bridge-active');
        }, 2000);
    }
    
    animateTTSCommunication() {
        // Trigger visual feedback for TTS communication
        const ttsContainer = document.getElementById('bp-tts-agent-container');
        ttsContainer.classList.add('bp-tts-speaking');
        
        // Remove the animation after completion
        setTimeout(() => {
            ttsContainer.classList.remove('bp-tts-speaking');
        }, 3000);
    }
    
    async callBeyondPresenceAPI(text) {
        // Try direct API call to Beyond Presence
        try {
            const response = await fetch('https://api.bey.dev/v1/tts', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    'Authorization': 'Bearer sk-ofC3_OBlsxstSSgx_cjKLivHZxzu_i_OOjgp99GgFIk'
                },
                body: JSON.stringify({
                    text: text,
                    voice: 'natural',
                    speed: 1.0,
                    pitch: 1.0,
                    volume: 0.8,
                    avatar_id: 'a1a9da9f-948f-4328-ad6b-0c3ce8c529a7'
                })
            });
            
            if (response.ok) {
                console.log('Beyond Presence API TTS call successful');
            } else {
                console.log('Beyond Presence API TTS call failed:', response.status);
            }
        } catch (error) {
            console.log('Beyond Presence API TTS call error:', error);
        }
    }
    
    fallbackTTS(text) {
        // Fallback TTS using Web Speech API
        if ('speechSynthesis' in window) {
            // Stop any current speech
            window.speechSynthesis.cancel();
            
            const utterance = new SpeechSynthesisUtterance(text);
            utterance.rate = 0.9;
            utterance.pitch = 1.0;
            utterance.volume = 0.8;
            
            // Try to use a natural voice
            const voices = window.speechSynthesis.getVoices();
            const naturalVoice = voices.find(voice => 
                voice.name.includes('Natural') || 
                voice.name.includes('Neural') || 
                voice.name.includes('Premium')
            );
            if (naturalVoice) {
                utterance.voice = naturalVoice;
            }
            
            utterance.onstart = () => {
                console.log('Fallback TTS started speaking:', text);
                this.animateTTSCommunication();
            };
            
            utterance.onend = () => {
                console.log('Fallback TTS finished speaking');
            };
            
            utterance.onerror = (event) => {
                console.error('Fallback TTS error:', event.error);
            };
            
            window.speechSynthesis.speak(utterance);
        } else {
            console.warn('Speech synthesis not supported, cannot provide fallback TTS');
        }
    }

    updateSpeechStatus(message) {
        const speechText = document.getElementById('speech-text');
        speechText.textContent = message;
    }

    addMessageToChat(role, content) {
        const chatMessages = document.getElementById('chat-messages');
        const messageDiv = document.createElement('div');
        messageDiv.className = `message ${role}`;
        
        const timestamp = new Date().toLocaleTimeString();
        messageDiv.innerHTML = `
            <div>${content}</div>
            <div class="message-timestamp">${timestamp}</div>
        `;
        
        chatMessages.appendChild(messageDiv);
        chatMessages.scrollTop = chatMessages.scrollHeight;
    }

    updateCollectedInfo(info) {
        const collectedInfoDiv = document.getElementById('collected-info');
        
        if (!info || Object.keys(info).length === 0) {
            collectedInfoDiv.innerHTML = '<p>No information collected yet.</p>';
            return;
        }
        
        let html = '';
        for (const [key, value] of Object.entries(info)) {
            if (value && value !== 'null') {
                html += `
                    <div class="info-item">
                        <span class="info-key">${this.formatKey(key)}:</span> ${value}
                    </div>
                `;
            }
        }
        
        collectedInfoDiv.innerHTML = html || '<p>No information collected yet.</p>';
    }

    formatKey(key) {
        return key.charAt(0).toUpperCase() + key.slice(1).replace(/_/g, ' ');
    }

    async generateReport() {
        if (!this.conversationId) {
            this.showError('No active conversation found.');
            return;
        }

        this.setLoading(true);

        try {
            const response = await fetch(`/api/conversation/${this.conversationId}/report`);
            
            if (response.ok) {
                const reportData = await response.json();
                this.showReport(reportData);
            } else {
                this.showError('Failed to generate report. Please try again.');
            }
        } catch (error) {
            console.error('Error generating report:', error);
            this.showError('Error generating report. Please try again.');
        } finally {
            this.setLoading(false);
        }
    }

    showReport(reportData) {
        const modal = document.getElementById('report-modal');
        const reportContent = document.getElementById('report-content');
        
        let html = `
            <div class="report-section">
                <h3>📊 Report Status</h3>
                <p>${reportData.report_status}</p>
            </div>
        `;
        
        if (reportData.hr_email) {
            html += `
                <div class="report-section">
                    <h3>📧 HR Email</h3>
                    <div class="hr-email">${reportData.hr_email}</div>
                </div>
            `;
        }
        
        if (reportData.speech_transcription) {
            html += `
                <div class="report-section">
                    <h3>🎤 Speech Transcription</h3>
                    <p><strong>Transcribed Text:</strong> ${reportData.speech_transcription.transcribed_text}</p>
                    <p><strong>Confidence:</strong> ${reportData.speech_transcription.confidence}</p>
                    <p><strong>Timestamp:</strong> ${new Date(reportData.speech_transcription.timestamp).toLocaleString()}</p>
                </div>
            `;
        }
        
        reportContent.innerHTML = html;
        modal.style.display = 'block';
    }

    setLoading(loading) {
        this.isLoading = loading;
        const sendButton = document.getElementById('send-button');
        const messageInput = document.getElementById('message-input');
        
        if (loading) {
            sendButton.disabled = true;
            sendButton.textContent = 'Sending...';
            messageInput.disabled = true;
        } else {
            sendButton.disabled = false;
            sendButton.textContent = 'Send';
            messageInput.disabled = false;
        }
    }

    setSpeakingState(speaking) {
        this.isSpeaking = speaking;
        // Visual feedback for speaking state can be added here
    }

    showError(message) {
        const errorDisplay = document.getElementById('error-display');
        const errorMessage = document.getElementById('error-message');
        
        errorMessage.textContent = message;
        errorDisplay.style.display = 'block';
        
        // Hide error after 5 seconds
        setTimeout(() => {
            errorDisplay.style.display = 'none';
        }, 5000);
    }
}

// Initialize the app when the page loads
let app;
document.addEventListener('DOMContentLoaded', () => {
    app = new BeyondPresenceSpeechBridgeApp();
});
