// Audio/Video Enhanced Harassment Reporting System - Frontend
class AudioVideoHarassmentReportingApp {
    constructor() {
        this.conversationId = null;
        this.isLoading = false;
        this.currentAudio = null;
        this.currentVideo = null;
        this.initializeEventListeners();
        this.startConversation();
    }

    initializeEventListeners() {
        const messageInput = document.getElementById('message-input');
        const sendButton = document.getElementById('send-button');
        const generateReportButton = document.getElementById('generate-report');
        const playAudioButton = document.getElementById('play-audio');
        const stopAudioButton = document.getElementById('stop-audio');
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

        // Audio controls
        playAudioButton.addEventListener('click', () => {
            this.playAudio();
        });

        stopAudioButton.addEventListener('click', () => {
            this.stopAudio();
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
                
                // Handle audio/video
                this.handleAudioVideo(data);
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
                
                // Handle audio/video
                this.handleAudioVideo(data);
                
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
        // Handle video
        if (data.video_url) {
            this.playVideo(data.video_url);
        } else if (data.error) {
            console.warn('Video generation error:', data.error);
            this.showVideoPlaceholder();
        }

        // Handle audio
        if (data.audio_url) {
            this.setupAudio(data.audio_url);
        } else if (data.error) {
            console.warn('Audio generation error:', data.error);
        }
    }

    playVideo(videoUrl) {
        const videoElement = document.getElementById('avatar-video');
        const placeholder = document.getElementById('video-placeholder');
        
        if (videoUrl) {
            videoElement.src = videoUrl;
            videoElement.style.display = 'block';
            placeholder.style.display = 'none';
            
            // Show loading while video loads
            videoElement.addEventListener('loadstart', () => {
                placeholder.innerHTML = '<div class="video-loading">🎬 Generating video...</div>';
                placeholder.style.display = 'flex';
            });
            
            videoElement.addEventListener('canplay', () => {
                placeholder.style.display = 'none';
                videoElement.style.display = 'block';
            });
            
            videoElement.addEventListener('error', () => {
                placeholder.innerHTML = '<div class="avatar-icon">🤖</div><p>Video unavailable</p>';
                placeholder.style.display = 'flex';
                videoElement.style.display = 'none';
            });
        } else {
            this.showVideoPlaceholder();
        }
    }

    showVideoPlaceholder() {
        const videoElement = document.getElementById('avatar-video');
        const placeholder = document.getElementById('video-placeholder');
        
        videoElement.style.display = 'none';
        placeholder.innerHTML = '<div class="avatar-icon">🤖</div><p>AI Assistant Ready</p>';
        placeholder.style.display = 'flex';
    }

    setupAudio(audioUrl) {
        if (audioUrl) {
            this.currentAudio = new Audio(audioUrl);
            this.currentAudio.addEventListener('canplay', () => {
                document.getElementById('play-audio').style.display = 'inline-block';
            });
            
            this.currentAudio.addEventListener('ended', () => {
                document.getElementById('play-audio').style.display = 'inline-block';
                document.getElementById('stop-audio').style.display = 'none';
            });
        }
    }

    playAudio() {
        if (this.currentAudio) {
            this.currentAudio.play().then(() => {
                document.getElementById('play-audio').style.display = 'none';
                document.getElementById('stop-audio').style.display = 'inline-block';
            }).catch(error => {
                console.error('Error playing audio:', error);
                this.showError('Could not play audio. Please try again.');
            });
        }
    }

    stopAudio() {
        if (this.currentAudio) {
            this.currentAudio.pause();
            this.currentAudio.currentTime = 0;
            document.getElementById('play-audio').style.display = 'inline-block';
            document.getElementById('stop-audio').style.display = 'none';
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
        
        if (reportData.audio_url || reportData.video_url) {
            html += `
                <div class="report-section">
                    <h3>🎤 Audio/Video Summary</h3>
            `;
            
            if (reportData.video_url) {
                html += `
                    <video controls style="width: 100%; max-width: 400px; margin: 10px 0;">
                        <source src="${reportData.video_url}" type="video/mp4">
                        Your browser does not support the video tag.
                    </video>
                `;
            }
            
            if (reportData.audio_url) {
                html += `
                    <audio controls style="width: 100%; margin: 10px 0;">
                        <source src="${reportData.audio_url}" type="audio/mpeg">
                        Your browser does not support the audio tag.
                    </audio>
                `;
            }
            
            html += `</div>`;
        }
        
        reportContent.innerHTML = html;
        modal.style.display = 'block';
        
        // Handle audio/video for report
        this.handleAudioVideo(reportData);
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
document.addEventListener('DOMContentLoaded', () => {
    new AudioVideoHarassmentReportingApp();
});
