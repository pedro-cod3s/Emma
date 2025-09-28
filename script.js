// Configuration
const API_BASE_URL = 'http://localhost:8000';

// State management
let currentConversationId = null;
let isWaitingForResponse = false;

// DOM elements
const welcomeScreen = document.getElementById('welcome-screen');
const chatScreen = document.getElementById('chat-screen');
const startForm = document.getElementById('start-form');
const chatForm = document.getElementById('chat-form');
const messageInput = document.getElementById('message-input');
const chatMessages = document.getElementById('chat-messages');
const progressText = document.getElementById('progress-text');
const progressFill = document.getElementById('progress-fill');
const statusBtn = document.getElementById('status-btn');
const reportBtn = document.getElementById('report-btn');
const statusModal = document.getElementById('status-modal');
const reportModal = document.getElementById('report-modal');
const statusContent = document.getElementById('status-content');
const reportContent = document.getElementById('report-content');

// Initialize the application
document.addEventListener('DOMContentLoaded', function() {
    initializeEventListeners();
    showWelcomeScreen();
});

// Event listeners
function initializeEventListeners() {
    // Start form submission
    startForm.addEventListener('submit', handleStartConversation);
    
    // Chat form submission
    chatForm.addEventListener('submit', handleSendMessage);
    
    // Status button
    statusBtn.addEventListener('click', showStatusModal);
    
    // Report button
    reportBtn.addEventListener('click', showReportModal);
    
    // Modal close buttons
    document.querySelectorAll('.close-btn').forEach(btn => {
        btn.addEventListener('click', closeModals);
    });
    
    // Close modals when clicking outside
    window.addEventListener('click', function(event) {
        if (event.target.classList.contains('modal')) {
            closeModals();
        }
    });
    
    // Enter key in message input
    messageInput.addEventListener('keypress', function(e) {
        if (e.key === 'Enter' && !e.shiftKey) {
            e.preventDefault();
            if (!isWaitingForResponse) {
                handleSendMessage(e);
            }
        }
    });
}

// Show welcome screen
function showWelcomeScreen() {
    welcomeScreen.classList.add('active');
    chatScreen.classList.remove('active');
    currentConversationId = null;
}

// Show chat screen
function showChatScreen() {
    welcomeScreen.classList.remove('active');
    chatScreen.classList.add('active');
    messageInput.focus();
}

// Handle start conversation
async function handleStartConversation(e) {
    e.preventDefault();
    
    const formData = new FormData(startForm);
    const userId = document.getElementById('user-id').value || 'anonymous_user';
    const language = document.getElementById('language').value;
    const anonymity = document.getElementById('anonymity').checked;
    
    try {
        showLoading(true);
        
        const response = await fetch(`${API_BASE_URL}/start`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                user_id: userId,
                language: language,
                anonymity_preference: anonymity
            })
        });
        
        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }
        
        const data = await response.json();
        currentConversationId = data.conversation_id;
        
        // Show chat screen
        showChatScreen();
        
        // Add initial assistant message
        addMessage('assistant', data.assistant_message);
        
        // Update progress
        updateProgress(data.progress);
        
    } catch (error) {
        console.error('Error starting conversation:', error);
        showError('Erreur lors du démarrage de la conversation. Veuillez réessayer.');
    } finally {
        showLoading(false);
    }
}

// Handle send message
async function handleSendMessage(e) {
    e.preventDefault();
    
    if (!currentConversationId || isWaitingForResponse) {
        return;
    }
    
    const message = messageInput.value.trim();
    if (!message) {
        return;
    }
    
    // Add user message to chat
    addMessage('user', message);
    messageInput.value = '';
    
    try {
        isWaitingForResponse = true;
        showTypingIndicator();
        
        const response = await fetch(`${API_BASE_URL}/message`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                conversation_id: currentConversationId,
                text: message
            })
        });
        
        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }
        
        const data = await response.json();
        
        // Remove typing indicator
        removeTypingIndicator();
        
        // Add assistant response
        addMessage('assistant', data.assistant_message);
        
        // Update progress
        updateProgress(data.progress);
        
        // Check if conversation is completed
        if (data.status === 'completed') {
            reportBtn.style.display = 'inline-flex';
            showCompletionMessage();
        }
        
    } catch (error) {
        console.error('Error sending message:', error);
        removeTypingIndicator();
        showError('Erreur lors de l\'envoi du message. Veuillez réessayer.');
    } finally {
        isWaitingForResponse = false;
    }
}

// Add message to chat
function addMessage(sender, text) {
    const messageDiv = document.createElement('div');
    messageDiv.className = `message ${sender}`;
    
    const headerDiv = document.createElement('div');
    headerDiv.className = 'message-header';
    headerDiv.textContent = sender === 'user' ? 'Vous' : 'Assistant';
    
    const textDiv = document.createElement('div');
    textDiv.textContent = text;
    
    messageDiv.appendChild(headerDiv);
    messageDiv.appendChild(textDiv);
    
    chatMessages.appendChild(messageDiv);
    chatMessages.scrollTop = chatMessages.scrollHeight;
}

// Show typing indicator
function showTypingIndicator() {
    const typingDiv = document.createElement('div');
    typingDiv.className = 'message assistant typing-indicator';
    typingDiv.id = 'typing-indicator';
    
    const headerDiv = document.createElement('div');
    headerDiv.className = 'message-header';
    headerDiv.textContent = 'Assistant';
    
    const textDiv = document.createElement('div');
    textDiv.innerHTML = '<div class="loading"></div> L\'assistant tape...';
    
    typingDiv.appendChild(headerDiv);
    typingDiv.appendChild(textDiv);
    
    chatMessages.appendChild(typingDiv);
    chatMessages.scrollTop = chatMessages.scrollHeight;
}

// Remove typing indicator
function removeTypingIndicator() {
    const typingIndicator = document.getElementById('typing-indicator');
    if (typingIndicator) {
        typingIndicator.remove();
    }
}

// Update progress
function updateProgress(progress) {
    if (progress) {
        const completed = progress.completed || 0;
        const total = progress.total_fields || 11;
        const percentage = (completed / total) * 100;
        
        progressText.textContent = `Progression: ${completed}/${total}`;
        progressFill.style.width = `${percentage}%`;
    }
}

// Show completion message
function showCompletionMessage() {
    const completionDiv = document.createElement('div');
    completionDiv.className = 'message assistant completion-message';
    completionDiv.style.background = 'linear-gradient(135deg, #27ae60, #2ecc71)';
    completionDiv.style.color = 'white';
    completionDiv.style.textAlign = 'center';
    completionDiv.style.fontWeight = 'bold';
    
    completionDiv.innerHTML = `
        <div class="message-header">Système</div>
        <div>🎉 Félicitations ! Votre signalement est maintenant complet. Vous pouvez consulter le rapport final.</div>
    `;
    
    chatMessages.appendChild(completionDiv);
    chatMessages.scrollTop = chatMessages.scrollHeight;
}

// Show status modal
async function showStatusModal() {
    if (!currentConversationId) {
        showError('Aucune conversation active.');
        return;
    }
    
    try {
        const response = await fetch(`${API_BASE_URL}/conversation/${currentConversationId}/status`);
        
        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }
        
        const data = await response.json();
        displayStatus(data);
        statusModal.classList.add('active');
        
    } catch (error) {
        console.error('Error fetching status:', error);
        showError('Erreur lors de la récupération du statut.');
    }
}

// Display status
function displayStatus(status) {
    statusContent.innerHTML = `
        <div class="status-item">
            <span><strong>ID de conversation:</strong></span>
            <span>${status.conversation_id}</span>
        </div>
        <div class="status-item">
            <span><strong>Statut:</strong></span>
            <span style="color: ${status.status === 'completed' ? '#27ae60' : '#f39c12'}">${status.status}</span>
        </div>
        <div class="status-item">
            <span><strong>Progression:</strong></span>
            <span>${status.progress.completed}/${status.progress.total_fields}</span>
        </div>
        <div class="status-item">
            <span><strong>Champ actuel:</strong></span>
            <span>${status.progress.current_field}</span>
        </div>
        <div class="status-item">
            <span><strong>Anonymat:</strong></span>
            <span>${status.anonymity_preference ? 'Activé' : 'Désactivé'}</span>
        </div>
        ${status.safety_alert ? `
        <div class="status-item" style="background: #f8d7da; border-left-color: #dc3545;">
            <span><strong>⚠️ Alerte de sécurité:</strong></span>
            <span>${status.safety_alert}</span>
        </div>
        ` : ''}
    `;
}

// Show report modal
async function showReportModal() {
    if (!currentConversationId) {
        showError('Aucune conversation active.');
        return;
    }
    
    try {
        const response = await fetch(`${API_BASE_URL}/conversation/${currentConversationId}/report`);
        
        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }
        
        const data = await response.json();
        displayReport(data);
        reportModal.classList.add('active');
        
    } catch (error) {
        console.error('Error fetching report:', error);
        showError('Erreur lors de la génération du rapport.');
    }
}

// Display report
function displayReport(report) {
    const answers = report.answers || {};
    const completedFields = report.completed_fields || [];
    
    reportContent.innerHTML = `
        <div class="report-section">
            <h4><i class="fas fa-info-circle"></i> Informations du rapport</h4>
            <div class="report-field">
                <strong>ID du rapport:</strong>
                <span>${report.report_id}</span>
            </div>
            <div class="report-field">
                <strong>Date de création:</strong>
                <span>${new Date(report.timestamp).toLocaleString('fr-FR')}</span>
            </div>
            <div class="report-field">
                <strong>Champs complétés:</strong>
                <span>${completedFields.length} champs</span>
            </div>
        </div>
        
        <div class="report-section">
            <h4><i class="fas fa-user"></i> Informations du signalant</h4>
            ${answers.reporter_name ? `
            <div class="report-field">
                <strong>Nom:</strong>
                <span>${answers.reporter_name}</span>
            </div>
            ` : ''}
            ${answers.reporter_email ? `
            <div class="report-field">
                <strong>Email:</strong>
                <span>${answers.reporter_email}</span>
            </div>
            ` : ''}
            ${answers.reporter_department ? `
            <div class="report-field">
                <strong>Département:</strong>
                <span>${answers.reporter_department}</span>
            </div>
            ` : ''}
        </div>
        
        <div class="report-section">
            <h4><i class="fas fa-exclamation-triangle"></i> Détails de l'incident</h4>
            ${answers.incident_date ? `
            <div class="report-field">
                <strong>Date de l'incident:</strong>
                <span>${answers.incident_date}</span>
            </div>
            ` : ''}
            ${answers.incident_location ? `
            <div class="report-field">
                <strong>Lieu:</strong>
                <span>${answers.incident_location}</span>
            </div>
            ` : ''}
            ${answers.harasser_name ? `
            <div class="report-field">
                <strong>Personne(s) impliquée(s):</strong>
                <span>${answers.harasser_name}</span>
            </div>
            ` : ''}
            ${answers.harassment_type ? `
            <div class="report-field">
                <strong>Type de harcèlement:</strong>
                <span>${answers.harassment_type}</span>
            </div>
            ` : ''}
            ${answers.incident_description ? `
            <div class="report-field">
                <strong>Description:</strong>
                <span>${answers.incident_description}</span>
            </div>
            ` : ''}
            ${answers.witnesses ? `
            <div class="report-field">
                <strong>Témoins:</strong>
                <span>${answers.witnesses}</span>
            </div>
            ` : ''}
            ${answers.impact_description ? `
            <div class="report-field">
                <strong>Impact:</strong>
                <span>${answers.impact_description}</span>
            </div>
            ` : ''}
        </div>
        
        <div class="report-section">
            <h4><i class="fas fa-cog"></i> Préférences</h4>
            <div class="report-field">
                <strong>Anonymat:</strong>
                <span>${report.anonymity_preference ? 'Activé' : 'Désactivé'}</span>
            </div>
        </div>
    `;
}

// Close modals
function closeModals() {
    statusModal.classList.remove('active');
    reportModal.classList.remove('active');
}

// Show loading state
function showLoading(show) {
    const submitBtn = startForm.querySelector('button[type="submit"]');
    if (show) {
        submitBtn.disabled = true;
        submitBtn.innerHTML = '<div class="loading"></div> Démarrage...';
    } else {
        submitBtn.disabled = false;
        submitBtn.innerHTML = '<i class="fas fa-comments"></i> Commencer le signalement';
    }
}

// Show error message
function showError(message) {
    // Create error message element
    const errorDiv = document.createElement('div');
    errorDiv.className = 'message assistant error-message';
    errorDiv.style.background = 'linear-gradient(135deg, #e74c3c, #c0392b)';
    errorDiv.style.color = 'white';
    errorDiv.style.textAlign = 'center';
    
    errorDiv.innerHTML = `
        <div class="message-header">Erreur</div>
        <div>⚠️ ${message}</div>
    `;
    
    chatMessages.appendChild(errorDiv);
    chatMessages.scrollTop = chatMessages.scrollHeight;
    
    // Auto-remove after 5 seconds
    setTimeout(() => {
        if (errorDiv.parentNode) {
            errorDiv.remove();
        }
    }, 5000);
}

// Utility function to format field names
function formatFieldName(fieldName) {
    const fieldMap = {
        'reporter_name': 'Nom du signalant',
        'reporter_email': 'Email',
        'reporter_department': 'Département',
        'incident_date': 'Date de l\'incident',
        'incident_location': 'Lieu de l\'incident',
        'harasser_name': 'Personne(s) impliquée(s)',
        'incident_description': 'Description de l\'incident',
        'harassment_type': 'Type de harcèlement',
        'witnesses': 'Témoins',
        'impact_description': 'Impact sur la personne',
        'anonymity_preference': 'Préférence d\'anonymat'
    };
    
    return fieldMap[fieldName] || fieldName;
}

