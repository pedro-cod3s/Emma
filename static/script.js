// Web Instant AI Harassment Reporting System - Frontend
class HarassmentReportingApp {
    constructor() {
        this.conversationId = null;
        this.isLoading = false;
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
    }

    async startConversation() {
        try {
            const response = await fetch('/api/start', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ user_id: 'web_user' })
            });

            if (response.ok) {
                const data = await response.json();
                this.conversationId = data.conversation_id;
                console.log('Conversation started:', this.conversationId);
            } else {
                console.error('Failed to start conversation');
            }
        } catch (error) {
            console.error('Error starting conversation:', error);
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

    addMessageToChat(role, content) {
        const chatMessages = document.getElementById('chat-messages');
        const messageDiv = document.createElement('div');
        messageDiv.className = `message ${role}`;
        
        if (role === 'assistant') {
            messageDiv.innerHTML = `<div class="message-content"><strong>Ana:</strong> ${content}</div>`;
        } else {
            messageDiv.innerHTML = `<div class="message-content"><strong>You:</strong> ${content}</div>`;
        }
        
        chatMessages.appendChild(messageDiv);
        chatMessages.scrollTop = chatMessages.scrollHeight;
    }

    updateCollectedInfo(collectedInfo) {
        const collectedInfoDiv = document.getElementById('collected-info');
        
        if (Object.keys(collectedInfo).length === 0) {
            collectedInfoDiv.innerHTML = '<p>No information collected yet.</p>';
            return;
        }

        let html = '';
        for (const [key, value] of Object.entries(collectedInfo)) {
            if (value && value !== 'null') {
                const displayKey = this.formatKey(key);
                html += `<div class="info-item"><strong>${displayKey}:</strong> ${value}</div>`;
            }
        }
        
        collectedInfoDiv.innerHTML = html;
    }

    formatKey(key) {
        const keyMap = {
            'name': 'Name',
            'email': 'Email',
            'department': 'Department',
            'incident': 'Incident',
            'harasser': 'Harasser',
            'witnesses': 'Witnesses',
            'location': 'Location'
        };
        return keyMap[key] || key.charAt(0).toUpperCase() + key.slice(1);
    }

    async generateReport() {
        if (!this.conversationId) return;

        this.setLoading(true);

        try {
            const response = await fetch(`/api/conversation/${this.conversationId}/report`);
            
            if (response.ok) {
                const data = await response.json();
                this.showReport(data);
            } else {
                alert('Failed to generate report. Please try again.');
            }
        } catch (error) {
            console.error('Error generating report:', error);
            alert('Failed to generate report. Please try again.');
        } finally {
            this.setLoading(false);
        }
    }

    showReport(reportData) {
        const modal = document.getElementById('report-modal');
        const reportContent = document.getElementById('report-content');
        
        let html = `
            <div class="report-section">
                <h4>📋 Report Details</h4>
                <p><strong>Report ID:</strong> ${reportData.report_id}</p>
                <p><strong>Generated:</strong> ${new Date(reportData.timestamp).toLocaleString()}</p>
                <p><strong>Status:</strong> ${reportData.report_status || 'Generated'}</p>
            </div>
        `;

        // Show HR Email if available
        if (reportData.hr_email) {
            html += `
                <div class="report-section">
                    <h4>📧 HR Email Report</h4>
                    <div class="hr-email">
                        <pre>${reportData.hr_email}</pre>
                    </div>
                </div>
            `;
        }

        // Show collected information
        if (Object.keys(reportData.collected_information).length > 0) {
            html += '<div class="report-section"><h4>👤 Collected Information</h4>';
            for (const [key, value] of Object.entries(reportData.collected_information)) {
                if (value && value !== 'null') {
                    const displayKey = this.formatKey(key);
                    html += `<p><strong>${displayKey}:</strong> ${value}</p>`;
                }
            }
            html += '</div>';
        }

        // Show conversation summary
        html += '<div class="report-section"><h4>💬 Full Conversation</h4>';
        reportData.conversation_summary.forEach((msg, index) => {
            const role = msg.role === 'assistant' ? 'Ana' : 'You';
            html += `<p><strong>${role}:</strong> ${msg.content}</p>`;
        });
        html += '</div>';

        reportContent.innerHTML = html;
        modal.style.display = 'block';
    }

    setLoading(loading) {
        this.isLoading = loading;
        const sendButton = document.getElementById('send-button');
        const messageInput = document.getElementById('message-input');
        
        if (loading) {
            sendButton.innerHTML = '<div class="loading"></div>';
            sendButton.disabled = true;
            messageInput.disabled = true;
        } else {
            sendButton.innerHTML = 'Send';
            sendButton.disabled = false;
            messageInput.disabled = false;
            messageInput.focus();
        }
    }
}

// Initialize the app when the page loads
document.addEventListener('DOMContentLoaded', () => {
    new HarassmentReportingApp();
});