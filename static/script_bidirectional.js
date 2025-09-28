// Bidirectional Beyond Presence Harassment Reporting System - Frontend
class BidirectionalBeyondPresenceApp {
    constructor() {
        this.conversationId = null;
        this.isLoading = false;
        this.speechSynthesis = window.speechSynthesis;
        this.currentUtterance = null;
        this.isSpeaking = false;
        this.beyondPresenceIframe = null;
        this.communicationLog = [];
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
                console.log('Conversation started:', this.conversationId);
                
                // Add initial message to chat
                this.addMessageToChat('assistant', data.assistant_message);
                
                // Handle Beyond Presence data
                this.handleBeyondPresenceData(data.beyond_presence_data);
                
                // Log initial communication
                this.logCommunication('system', 'Conversation started with Beyond Presence integration');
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

        // Log user message to Beyond Presence
        this.logCommunication('user', `User said: "${message}"`);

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
                
                // Handle Beyond Presence data
                this.handleBeyondPresenceData(data.beyond_presence_data);
                
                // Log HR assistant response
                this.logCommunication('assistant', `HR Assistant responded: "${data.assistant_message}"`);
                
                // Send to Beyond Presence for reading
                this.sendToBeyondPresence(message, data.assistant_message);
                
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

    handleBeyondPresenceData(data) {
        if (data && data.communication_type === 'bidirectional') {
            console.log('Beyond Presence bidirectional data:', data);
            this.updateCommunicationStatus('Beyond Presence communication active');
        }
    }

    sendToBeyondPresence(userMessage, hrResponse) {
        // Send communication data to Beyond Presence
        if (this.beyondPresenceIframe && this.beyondPresenceIframe.contentWindow) {
            try {
                const communicationData = {
                    type: 'bidirectional_communication',
                    user_message: userMessage,
                    hr_response: hrResponse,
                    conversation_id: this.conversationId,
                    timestamp: new Date().toISOString()
                };
                
                this.beyondPresenceIframe.contentWindow.postMessage(communicationData, 'https://bey.chat');
                console.log('Sent to Beyond Presence:', communicationData);
                
                // Also send to our backend for logging
                this.logBeyondPresenceCommunication(userMessage, hrResponse);
                
            } catch (error) {
                console.error('Error sending to Beyond Presence:', error);
            }
        }
    }

    async logBeyondPresenceCommunication(userMessage, hrResponse) {
        try {
            const response = await fetch('/api/beyond-presence/message', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    conversation_id: this.conversationId,
                    user_message: userMessage,
                    hr_response: hrResponse
                })
            });

            if (response.ok) {
                console.log('Beyond Presence communication logged successfully');
            }
        } catch (error) {
            console.error('Error logging Beyond Presence communication:', error);
        }
    }

    logCommunication(type, message) {
        const timestamp = new Date().toLocaleTimeString();
        const logEntry = {
            type: type,
            message: message,
            timestamp: timestamp
        };
        
        this.communicationLog.push(logEntry);
        this.updateCommunicationLog();
    }

    updateCommunicationLog() {
        const logContent = document.getElementById('communication-log');
        
        if (this.communicationLog.length === 0) {
            logContent.innerHTML = '<p>Communication log will appear here...</p>';
            return;
        }
        
        let html = '';
        this.communicationLog.slice(-10).forEach(entry => { // Show last 10 entries
            html += `
                <div class="log-entry ${entry.type}">
                    <div>${entry.message}</div>
                    <div class="log-timestamp">${entry.timestamp}</div>
                </div>
            `;
        });
        
        logContent.innerHTML = html;
        logContent.scrollTop = logContent.scrollHeight;
    }

    updateCommunicationStatus(message) {
        const statusText = document.getElementById('status-text');
        const statusDot = document.querySelector('.status-dot');
        
        statusText.textContent = message;
        statusDot.classList.add('active');
        
        setTimeout(() => {
            statusDot.classList.remove('active');
        }, 2000);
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
        
        if (reportData.beyond_presence_communication) {
            html += `
                <div class="report-section">
                    <h3>🔄 Beyond Presence Communication</h3>
                    <p><strong>User Message:</strong> ${reportData.beyond_presence_communication.user_message}</p>
                    <p><strong>HR Response:</strong> ${reportData.beyond_presence_communication.hr_response}</p>
                    <p><strong>Timestamp:</strong> ${new Date(reportData.beyond_presence_communication.timestamp).toLocaleString()}</p>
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
    app = new BidirectionalBeyondPresenceApp();
});
