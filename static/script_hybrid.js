// Hybrid Audio/Video Enhanced Harassment Reporting System - Frontend
class HybridAudioVideoHarassmentReportingApp {
    constructor() {
        this.conversationId = null;
        this.isLoading = false;
        this.speechSynthesis = window.speechSynthesis;
        this.currentUtterance = null;
        this.isSpeaking = false;
        this.currentAvatar = null;
        this.initializeEventListeners();
        this.startConversation();
    }

    initializeEventListeners() {
        const messageInput = document.getElementById('message-input');
        const sendButton = document.getElementById('send-button');
        const generateReportButton = document.getElementById('generate-report');
        const speakButton = document.getElementById('speak-text');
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

        // Speech controls
        speakButton.addEventListener('click', () => {
            this.speakLastResponse();
        });

        stopSpeechButton.addEventListener('click', () => {
            this.stopSpeech();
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
                
                // Add initial message to chat
                this.addMessageToChat('assistant', data.assistant_message);
                
                // Handle audio/video and avatar
                this.handleAudioVideo(data);
                this.updateAvatarInfo(data);
            } else {
                console.error('Failed to start conversation');
                this.showError('Failed to start conversation. Please refresh the page.');
            }
        } catch (error) {
            console.error('Error starting conversation:', error);
            this.showError('Error starting conversation. Please check your connection.');
        }
    }

    async sendMessage() {
        const messageInput = document.getElementById('message-input');
        const message = messageInput.value.trim();

        if (!message || this.isLoading) return;

        // Add user message to chat
        this.addMessageToChat('user', message);
        messageInput.value = '';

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
                
                // Add AI response to chat
                this.addMessageToChat('assistant', data.assistant_message);
                
                // Handle audio/video and avatar
                this.handleAudioVideo(data);
                this.updateAvatarInfo(data);
                
                // Update collected information
                this.updateCollectedInfo(data.collected_info);
                
                // Show generate report button if we have enough info
                const requiredFields = ['name', 'email', 'incident'];
                const hasRequiredInfo = requiredFields.every(field => 
                    data.collected_info[field] && data.collected_info[field] !== 'null'
                );
                
                // Also check if AI is suggesting report generation
                const aiSuggestsReport = data.assistant_message.toLowerCase().includes('report') || 
                                       data.assistant_message.toLowerCase().includes('generate') ||
                                       data.assistant_message.toLowerCase().includes('create');
                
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

    handleAudioVideo(data) {
        // Store text for speech
        if (data.text_for_speech) {
            this.lastResponseText = data.text_for_speech;
            document.getElementById('speak-text').style.display = 'inline-block';
        }

        // Handle avatar animation
        this.animateAvatar();
    }

    updateAvatarInfo(data) {
        const avatarDisplay = document.getElementById('avatar-display');
        const avatarName = document.querySelector('.avatar-name');
        const avatarStatus = document.querySelector('.avatar-status');
        
        if (data.avatar_name) {
            this.currentAvatar = data.avatar_name;
            avatarName.textContent = data.avatar_name;
        }
        
        if (data.avatar_status) {
            avatarStatus.textContent = data.avatar_status;
        }
        
        // Add Beyond Presence styling if it's a real avatar
        if (data.avatar_id && data.avatar_id !== 'fallback') {
            avatarDisplay.classList.add('beyond-presence-avatar');
        } else {
            avatarDisplay.classList.remove('beyond-presence-avatar');
        }
    }

    animateAvatar() {
        const avatarDisplay = document.getElementById('avatar-display');
        const avatarFace = avatarDisplay.querySelector('.avatar-face');
        const avatarMouth = avatarDisplay.querySelector('.avatar-mouth');
        
        // Add speaking animation
        avatarFace.classList.add('speaking');
        avatarMouth.classList.add('speaking');
        
        // Remove speaking animation after a delay
        setTimeout(() => {
            avatarFace.classList.remove('speaking');
            avatarMouth.classList.remove('speaking');
        }, 2000);
    }

    speakLastResponse() {
        if (this.lastResponseText && !this.isSpeaking) {
            this.stopSpeech(); // Stop any current speech
            
            this.currentUtterance = new SpeechSynthesisUtterance(this.lastResponseText);
            
            // Configure voice
            const voices = this.speechSynthesis.getVoices();
            const preferredVoice = voices.find(voice => 
                voice.lang.startsWith('en') && voice.name.includes('Female')
            ) || voices.find(voice => voice.lang.startsWith('en')) || voices[0];
            
            if (preferredVoice) {
                this.currentUtterance.voice = preferredVoice;
            }
            
            this.currentUtterance.rate = 0.9;
            this.currentUtterance.pitch = 1.0;
            this.currentUtterance.volume = 0.8;
            
            this.speechSynthesis.speak(this.currentUtterance);
        }
    }

    stopSpeech() {
        if (this.speechSynthesis.speaking) {
            this.speechSynthesis.cancel();
        }
        this.setSpeakingState(false);
    }

    setSpeakingState(speaking) {
        this.isSpeaking = speaking;
        const avatarDisplay = document.getElementById('avatar-display');
        const speakButton = document.getElementById('speak-text');
        const stopButton = document.getElementById('stop-speech');
        const audioVisualizer = document.querySelector('.audio-visualizer');
        
        if (speaking) {
            avatarDisplay.classList.add('speaking');
            avatarDisplay.classList.remove('idle');
            speakButton.style.display = 'none';
            stopButton.style.display = 'inline-block';
            if (audioVisualizer) {
                audioVisualizer.style.display = 'flex';
            }
        } else {
            avatarDisplay.classList.remove('speaking');
            avatarDisplay.classList.add('idle');
            speakButton.style.display = 'inline-block';
            stopButton.style.display = 'none';
            if (audioVisualizer) {
                audioVisualizer.style.display = 'none';
            }
        }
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
        
        if (reportData.text_for_speech) {
            html += `
                <div class="report-section">
                    <h3>🎤 Audio Summary</h3>
                    <p>Click "Speak Response" to hear the report summary.</p>
                    <button onclick="app.speakReportSummary('${reportData.text_for_speech.replace(/'/g, "\\'")}')" class="audio-btn">
                        🔊 Speak Report Summary
                    </button>
                </div>
            `;
        }
        
        if (reportData.avatar_name) {
            html += `
                <div class="report-section">
                    <h3>🤖 Avatar Information</h3>
                    <p>Generated by: <strong>${reportData.avatar_name}</strong></p>
                    <p>Status: <strong>${reportData.avatar_status || 'Available'}</strong></p>
                </div>
            `;
        }
        
        reportContent.innerHTML = html;
        modal.style.display = 'block';
        
        // Store report text for speech
        this.lastResponseText = reportData.text_for_speech;
    }

    speakReportSummary(text) {
        if (text && !this.isSpeaking) {
            this.stopSpeech();
            
            this.currentUtterance = new SpeechSynthesisUtterance(text);
            
            const voices = this.speechSynthesis.getVoices();
            const preferredVoice = voices.find(voice => 
                voice.lang.startsWith('en') && voice.name.includes('Female')
            ) || voices.find(voice => voice.lang.startsWith('en')) || voices[0];
            
            if (preferredVoice) {
                this.currentUtterance.voice = preferredVoice;
            }
            
            this.currentUtterance.rate = 0.8;
            this.currentUtterance.pitch = 1.0;
            this.currentUtterance.volume = 0.8;
            
            this.speechSynthesis.speak(this.currentUtterance);
        }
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
    app = new HybridAudioVideoHarassmentReportingApp();
});
