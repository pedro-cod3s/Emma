// Beyond Presence Only - Speech-to-Text + HR Assistant Frontend
class BeyondPresenceOnlyApp {
    constructor() {
        this.conversationId = null;
        this.isLoading = false;
        this.speechSynthesis = window.speechSynthesis;
        this.currentUtterance = null;
        this.isSpeaking = false;
        this.beyondPresenceIframe = null;
        this.initializeEventListeners();
        this.startConversation();
    }

    initializeEventListeners() {
        const messageInput = document.getElementById('message-input');
        const sendButton = document.getElementById('send-button');
        const generateReportButton = document.getElementById('generate-report');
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
                window.conversationId = this.conversationId; // Make it globally available
                console.log('Conversation started:', this.conversationId);
                
                // Add initial HR assistant message to chat
                this.addMessageToChat('assistant', data.hr_assistant_message);
                
                // Handle Beyond Presence data
                this.handleBeyondPresenceData(data.beyond_presence_data);
                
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

    async sendMessage() {
        const messageInput = document.getElementById('message-input');
        const message = messageInput.value.trim();

        if (!message || this.isLoading) return;

        // Add user message to chat
        this.addMessageToChat('user', message);
        messageInput.value = '';

        // Add Beyond Presence communication message
        this.addMessageToChat('bp-communication', 'Beyond Presence is passing your message to the HR Assistant...');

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
                
                // Handle Beyond Presence data
                this.handleBeyondPresenceData(data.beyond_presence_data);
                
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

    handleBeyondPresenceData(data) {
        if (data && data.type === 'beyond_presence_communication') {
            console.log('Beyond Presence communication data:', data);
            this.updateBPStatus('Beyond Presence is handling speech-to-text and communication');
        }
    }

    sendToBeyondPresence(userInput, hrResponse) {
        // Send communication data to Beyond Presence
        if (this.beyondPresenceIframe && this.beyondPresenceIframe.contentWindow) {
            try {
                const bpData = {
                    type: 'beyond_presence_communication',
                    user_input: userInput,
                    hr_response: hrResponse,
                    conversation_id: this.conversationId,
                    timestamp: new Date().toISOString(),
                    role: 'beyond_presence_only'
                };
                
                this.beyondPresenceIframe.contentWindow.postMessage(bpData, 'https://bey.chat');
                console.log('Sent to Beyond Presence:', bpData);
                
                // Visual feedback for Beyond Presence communication
                this.animateBeyondPresenceCommunication();
                
            } catch (error) {
                console.error('Error sending to Beyond Presence:', error);
            }
        }
    }

    animateBeyondPresenceCommunication() {
        // Trigger visual feedback for Beyond Presence communication
        const agentContainer = document.getElementById('agent-container');
        agentContainer.classList.add('bp-communication');
        
        // Remove the animation after completion
        setTimeout(() => {
            agentContainer.classList.remove('bp-communication');
        }, 2000);
    }

    updateBPStatus(message) {
        const bpInfo = document.getElementById('bp-info');
        const description = bpInfo.querySelector('.bp-description');
        description.textContent = message;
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
        
        if (reportData.beyond_presence_transcription) {
            html += `
                <div class="report-section">
                    <h3>🎤 Beyond Presence Transcription</h3>
                    <p><strong>Transcribed Text:</strong> ${reportData.beyond_presence_transcription.transcribed_text}</p>
                    <p><strong>Confidence:</strong> ${reportData.beyond_presence_transcription.confidence}</p>
                    <p><strong>Timestamp:</strong> ${new Date(reportData.beyond_presence_transcription.timestamp).toLocaleString()}</p>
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
    app = new BeyondPresenceOnlyApp();
});
