/**
 * Client management JavaScript for Discord Wash Bot Web App
 * Handles client claiming, completing, reassigning, and releasing
 */

// Server-side logging function (defined first)
function logToServer(type, message, error = null) {
    const logData = {
        type: type,
        message: message,
        timestamp: new Date().toISOString()
    };
    
    if (error) {
        logData.filename = error.filename || 'unknown';
        logData.lineno = error.lineno || 'unknown';
        logData.stack = error.stack || 'No stack trace';
    }
    
    // Also log to console for immediate debugging
    if (type === 'error') {
        console.error('🚨', message, error);
    } else {
        console.log(`📝 [${type.toUpperCase()}]`, message);
    }
    
    // Send to server (non-blocking)
    fetch('/api/clients/js-error', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify(logData)
    }).catch(err => {
        console.error('Failed to send log to server:', err);
    });
}

// Client management functions
const ClientManager = {
    // Claim a client with automatic Splashtop assignment
    async claimClient(clientId) {
        try {
            const response = await fetch(`/api/clients/${clientId}/claim`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                }
            });
            
            const data = await response.json();
            
            if (data.success) {
                // Show success message
                WashBotApp.showAlert(data.message, 'success');
                
                // Handle Splashtop assignment results
                if (data.splashtop_assigned) {
                    console.log(`Splashtop URL auto-assigned for ${data.client_name}`);
                } else if (data.prompt_needed) {
                    // Show Splashtop URL prompt modal immediately
                    this.showSplashtopPrompt(data.client_name, data.client_id);
                }
                
                // Update UI dynamically instead of full page reload
                this.updateClientUI(clientId, data);
            } else {
                WashBotApp.showAlert(data.message, 'error');
            }
        } catch (error) {
            WashBotApp.showAlert('Failed to claim client. Please try again.', 'error');
            console.error('Claim client error:', error);
        }
    },
    
    // Show Splashtop URL prompt modal
    showSplashtopPrompt(clientName, clientId) {
        const modalHtml = `
            <div class="modal fade" id="splashtopPromptModal" tabindex="-1" aria-labelledby="splashtopPromptModalLabel" aria-hidden="true">
                <div class="modal-dialog">
                    <div class="modal-content">
                        <div class="modal-header">
                            <h5 class="modal-title" id="splashtopPromptModalLabel">
                                <i class="bi bi-display"></i> Add Splashtop Link for ${clientName}
                            </h5>
                            <button type="button" class="btn-close" data-bs-dismiss="modal" aria-label="Close"></button>
                        </div>
                        <div class="modal-body">
                            <p>No Splashtop link found for <strong>${clientName}</strong>.</p>
                            <p>Would you like to add one now?</p>
                            
                            <div id="splashtopUrlInput" style="display: none;">
                                <div class="mb-3">
                                    <label for="splashtopUrl" class="form-label">Splashtop Web Client URL</label>
                                    <input type="url" class="form-control" id="splashtopUrl" 
                                           placeholder="https://my.splashtop.com/w/web_client/...">
                                    <div class="form-text">Paste the full Splashtop web client URL</div>
                                </div>
                            </div>
                        </div>
                        <div class="modal-footer">
                            <button type="button" class="btn btn-success" onclick="ClientManager.showUrlInput()">
                                <i class="bi bi-plus-circle"></i> Add URL
                            </button>
                            <button type="button" class="btn btn-warning" onclick="ClientManager.snoozePrompt('${clientName}')">
                                <i class="bi bi-clock"></i> Snooze (3 days)
                            </button>
                            <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">
                                <i class="bi bi-x-circle"></i> Skip
                            </button>
                        </div>
                        <div id="urlSubmitFooter" style="display: none;" class="modal-footer">
                            <button type="button" class="btn btn-primary" onclick="ClientManager.submitSplashtopUrl('${clientName}', ${clientId})">
                                <i class="bi bi-check-circle"></i> Save URL
                            </button>
                            <button type="button" class="btn btn-secondary" onclick="ClientManager.hideUrlInput()">
                                <i class="bi bi-arrow-left"></i> Back
                            </button>
                        </div>
                    </div>
                </div>
            </div>
        `;
        
        // Remove existing modal if present
        const existingModal = document.getElementById('splashtopPromptModal');
        if (existingModal) {
            existingModal.remove();
        }
        
        // Add modal to page
        document.body.insertAdjacentHTML('beforeend', modalHtml);
        
        // Show modal
        const modal = new bootstrap.Modal(document.getElementById('splashtopPromptModal'));
        modal.show();
    },
    
    // Show URL input in the prompt modal
    showUrlInput() {
        document.getElementById('splashtopUrlInput').style.display = 'block';
        document.querySelector('.modal-footer').style.display = 'none';
        document.getElementById('urlSubmitFooter').style.display = 'block';
        document.getElementById('splashtopUrl').focus();
    },
    
    // Hide URL input in the prompt modal
    hideUrlInput() {
        document.getElementById('splashtopUrlInput').style.display = 'none';
        document.querySelector('.modal-footer').style.display = 'block';
        document.getElementById('urlSubmitFooter').style.display = 'none';
    },
    
    // Submit Splashtop URL from prompt
    async submitSplashtopUrl(clientName, clientId) {
        const urlInput = document.getElementById('splashtopUrl');
        const splashtopUrl = urlInput.value.trim();
        
        if (!splashtopUrl) {
            WashBotApp.showAlert('Please enter a Splashtop URL', 'error');
            return;
        }
        
        if (!splashtopUrl.startsWith('https://my.splashtop.com/w/web_client/')) {
            WashBotApp.showAlert('Invalid URL format. Must be a my.splashtop.com web client URL.', 'error');
            return;
        }
        
        try {
            const response = await fetch('/api/splashtop/prompt/add-url', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({
                    client_name: clientName,
                    splashtop_url: splashtopUrl,
                    client_id: clientId
                })
            });
            
            const data = await response.json();
            
            if (data.success) {
                WashBotApp.showAlert(data.message, 'success');
                // Close modal
                const modal = bootstrap.Modal.getInstance(document.getElementById('splashtopPromptModal'));
                modal.hide();
                // Reload page to show updated client
                setTimeout(() => location.reload(), 1000);
            } else {
                WashBotApp.showAlert(data.message, 'error');
            }
        } catch (error) {
            WashBotApp.showAlert('Failed to save Splashtop URL. Please try again.', 'error');
            console.error('Submit Splashtop URL error:', error);
        }
    },
    
    // Snooze Splashtop prompt for a client
    async snoozePrompt(clientName) {
        try {
            const response = await fetch('/api/splashtop/prompt/snooze', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({
                    client_name: clientName
                })
            });
            
            const data = await response.json();
            
            if (data.success) {
                WashBotApp.showAlert(data.message, 'info');
                // Close modal
                const modal = bootstrap.Modal.getInstance(document.getElementById('splashtopPromptModal'));
                modal.hide();
            } else {
                WashBotApp.showAlert(data.message, 'error');
            }
        } catch (error) {
            WashBotApp.showAlert('Failed to snooze prompt. Please try again.', 'error');
            console.error('Snooze prompt error:', error);
        }
    },
    
    // Complete a client
    async completeClient(clientId) {
        try {
            const response = await fetch(`/api/clients/${clientId}/complete`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                }
            });
            
            const data = await response.json();
            
            if (data.success) {
                WashBotApp.showAlert(data.message, 'success');
                // Remove completed client card instantly
                this.removeCompletedClientUI(clientId, data);
                

            } else {
                WashBotApp.showAlert(data.message, 'error');
            }
        } catch (error) {
            WashBotApp.showAlert('Failed to complete client. Please try again.', 'error');
            console.error('Complete client error:', error);
        }
    },
    
    // Release a client back to available pool
    async releaseClient(clientId) {
        const confirmed = await WashBotApp.confirmAction(
            'Are you sure you want to release this client back to the available pool?',
            'Release Client'
        );
        
        if (!confirmed) return;
        
        try {
            const response = await fetch(`/api/clients/${clientId}/release`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                }
            });
            
            const data = await response.json();
            
            if (data.success) {
                WashBotApp.showAlert(data.message, 'success');
                setTimeout(() => location.reload(), 1000);
            } else {
                WashBotApp.showAlert(data.message, 'error');
            }
        } catch (error) {
            WashBotApp.showAlert('Failed to release client. Please try again.', 'error');
            console.error('Release client error:', error);
        }
    },
    
    // Reassign a client to another user
    async reassignClient(clientId, newAssignee) {
        if (!newAssignee || !newAssignee.trim()) {
            WashBotApp.showAlert('Please enter a valid username.', 'error');
            return;
        }
        
        try {
            const response = await fetch(`/api/clients/${clientId}/reassign`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({
                    new_assignee: newAssignee.trim()
                })
            });
            
            const data = await response.json();
            
            if (data.success) {
                WashBotApp.showAlert(data.message, 'success');
                setTimeout(() => location.reload(), 1000);
            } else {
                WashBotApp.showAlert(data.message, 'error');
            }
        } catch (error) {
            WashBotApp.showAlert('Failed to reassign client. Please try again.', 'error');
            console.error('Reassign client error:', error);
        }
    },
    
    // Launch Splashtop session
    async launchSplashtop(clientId) {
        try {
            const response = await fetch(`/api/splashtop/launch-session/${clientId}`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                }
            });
            
            const data = await response.json();
            
            if (data.success) {
                // Launch Splashtop web session in new window
                WashBotApp.showAlert(`Launching remote session for ${data.client_name}...`, 'success');
                
                // Open Splashtop web client in new window/tab
                const newWindow = window.open(
                    data.session_url, 
                    `splashtop_${data.client_name}`,
                    'width=1200,height=800,scrollbars=yes,resizable=yes,toolbar=no,menubar=no,location=no'
                );
                
                if (newWindow) {
                    // Success - window opened
                    WashBotApp.showAlert(
                        `Remote session opened in new window for ${data.client_name}!`, 
                        'success', 
                        3000
                    );
                } else {
                    // Popup blocked - show fallback
                    const fallbackMsg = `
                        <div class="mt-2">
                            <strong>Popup Blocked:</strong><br>
                            <a href="${data.session_url}" target="_blank" class="btn btn-sm btn-primary">
                                <i class="bi bi-box-arrow-up-right"></i> Open Splashtop Session
                            </a><br>
                            <small class="text-muted">Click the button above to open the remote session.</small>
                        </div>
                    `;
                    WashBotApp.showAlert(`Session ready! ${fallbackMsg}`, 'info', 10000);
                }
                
            } else if (data.needs_setup) {
                // Show computer setup modal
                this.showSplashtopSetupModal(clientId, data.message);
            } else {
                WashBotApp.showAlert(data.message, 'error');
            }
        } catch (error) {
            WashBotApp.showAlert('Failed to launch Splashtop session. Please try again.', 'error');
            console.error('Splashtop launch error:', error);
        }
    },
    
    // Show Splashtop computer setup modal
    showSplashtopSetupModal(clientId, message) {
        const modal = document.createElement('div');
        modal.className = 'modal fade';
        modal.innerHTML = `
            <div class="modal-dialog">
                <div class="modal-content">
                    <div class="modal-header">
                        <h5 class="modal-title">🖥️ Setup Splashtop Computer</h5>
                        <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
                    </div>
                    <div class="modal-body">
                        <div class="alert alert-info">
                            <i class="bi bi-info-circle"></i> ${message}
                        </div>
                        <div class="mb-3">
                            <label class="form-label">Splashtop Session URL:</label>
                            <input type="url" class="form-control" id="splashtopSessionUrl" 
                                   placeholder="https://my.splashtop.com/w/web_client/12345678">
                            <div class="form-text">Copy the full session URL from your Splashtop web console.</div>
                        </div>
                    </div>
                    <div class="modal-footer">
                        <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">Cancel</button>
                        <button type="button" class="btn btn-primary" onclick="ClientManager.assignSplashtopComputer(${clientId})">Save & Launch</button>
                    </div>
                </div>
            </div>
        `;
        
        document.body.appendChild(modal);
        const bsModal = new bootstrap.Modal(modal);
        bsModal.show();
        
        // Clean up modal when closed
        modal.addEventListener('hidden.bs.modal', () => {
            document.body.removeChild(modal);
        });
    },
    
    // Assign Splashtop session URL to client
    async assignSplashtopComputer(clientId) {
        const sessionUrl = document.getElementById('splashtopSessionUrl').value.trim();
        
        if (!sessionUrl) {
            WashBotApp.showAlert('Please enter a Splashtop session URL.', 'warning');
            return;
        }
        
        // Basic URL validation
        if (!sessionUrl.startsWith('https://my.splashtop.com/w/web_client/')) {
            WashBotApp.showAlert('Please enter a valid Splashtop session URL starting with https://my.splashtop.com/w/web_client/', 'warning');
            return;
        }
        
        try {
            const response = await fetch('/api/splashtop/assign-computer', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({
                    client_id: clientId,
                    session_url: sessionUrl
                })
            });
            
            const data = await response.json();
            
            if (data.success) {
                WashBotApp.showAlert('Computer ID assigned successfully!', 'success');
                
                // Close modal
                const modal = bootstrap.Modal.getInstance(document.querySelector('.modal'));
                modal.hide();
                
                // Launch session immediately
                setTimeout(() => {
                    this.launchSplashtop(clientId);
                }, 500);
                
                // Refresh page to show new Splashtop button
                setTimeout(() => {
                    location.reload();
                }, 2000);
                
            } else {
                WashBotApp.showAlert(data.message, 'error');
            }
        } catch (error) {
            WashBotApp.showAlert('Failed to assign computer ID. Please try again.', 'error');
            console.error('Assign computer error:', error);
        }
    },
    
    // Update UI dynamically after claiming a client
    updateClientUI(clientId, data) {
        try {
            // Find the client card in available clients and remove it
            const availableCard = document.querySelector(`[data-client-id="${clientId}"]`);
            if (availableCard) {
                // Add a smooth fade-out animation
                availableCard.style.transition = 'opacity 0.3s ease-out';
                availableCard.style.opacity = '0';
                
                setTimeout(() => {
                    availableCard.remove();
                    
                    // Update available clients count if it exists
                    const countElement = document.querySelector('.available-count');
                    if (countElement) {
                        const currentCount = parseInt(countElement.textContent) || 0;
                        countElement.textContent = Math.max(0, currentCount - 1);
                    }
                }, 300);
            }
            
            // Refresh page if needed for client updates
            if (window.location.pathname.includes('my-clients') || window.location.pathname.includes('available-clients')) {
                setTimeout(() => location.reload(), 500);
            }
            
        } catch (error) {
            console.error('Error updating client UI:', error);
            // Fallback to page reload if dynamic update fails
            setTimeout(() => location.reload(), 500);
        }
    },
    
    // Remove completed client card instantly from UI
    removeCompletedClientUI(clientId, data) {
        try {
            // Find the completed client card and remove it instantly
            const clientCard = document.querySelector(`[data-client-id="${clientId}"]`);
            if (clientCard) {
                // Remove immediately for instant feedback
                clientCard.remove();
                
                // Update client count if it exists
                const countElement = document.querySelector('.client-count, .my-clients-count');
                if (countElement) {
                    const currentCount = parseInt(countElement.textContent) || 0;
                    countElement.textContent = Math.max(0, currentCount - 1);
                }
            }
            
        } catch (error) {
            console.error('Error removing completed client UI:', error);
            // Fallback to page reload if dynamic update fails
            setTimeout(() => location.reload(), 500);
        }
    }
};

// Global functions will be bound in DOMContentLoaded

// Reassign modal functions
let currentReassignClientId = null;

window.showReassignModal = (clientId, clientName) => {
    currentReassignClientId = clientId;
    document.getElementById('reassignClientName').textContent = clientName;
    document.getElementById('newAssignee').value = '';
    
    const modal = new bootstrap.Modal(document.getElementById('reassignModal'));
    modal.show();
};

window.confirmReassign = async () => {
    const newAssignee = document.getElementById('newAssignee').value.trim();
    
    if (!newAssignee) {
        WashBotApp.showAlert('Please enter a username.', 'error');
        return;
    }
    
    if (currentReassignClientId) {
        await ClientManager.reassignClient(currentReassignClientId, newAssignee);
        
        // Close modal
        const modal = bootstrap.Modal.getInstance(document.getElementById('reassignModal'));
        modal.hide();
        
        currentReassignClientId = null;
    }
};

// Real-time data refresh function
window.refreshData = async () => {
    try {
        // Get current page path to determine what data to refresh
        const path = window.location.pathname;
        
        if (path.includes('/available-clients')) {
            // Refresh available clients data
            const response = await fetch('/api/clients/available');
            const data = await response.json();
            
            if (data.success) {
                // Update the page with new data (simplified refresh for now)
                console.log('Available clients refreshed');
            }
        } else if (path.includes('/my-clients')) {
            // My clients data refresh is now handled by modular JavaScript
            console.log('My clients page - using modular refresh');
        }
    } catch (error) {
        console.error('Data refresh error:', error);
    }
};

// Initialize client management features
document.addEventListener('DOMContentLoaded', () => {
    logToServer('debug', '🚀 CLIENT.JS LOADED - DOMContentLoaded fired');
    
    // Add global error handler for debugging
    window.addEventListener('error', (e) => {
        logToServer('error', `JavaScript Error: ${e.message}`, {
            filename: e.filename,
            lineno: e.lineno,
            stack: e.error ? e.error.stack : 'No stack trace'
        });
    });
    
    // Bind global functions for template use
    window.claimClient = ClientManager.claimClient.bind(ClientManager);
    window.completeClient = ClientManager.completeClient.bind(ClientManager);
    window.releaseClient = ClientManager.releaseClient.bind(ClientManager);
    window.launchSplashtop = ClientManager.launchSplashtop.bind(ClientManager);
    window.showSplashtopSetupModal = ClientManager.showSplashtopSetupModal.bind(ClientManager);
    
    // Event delegation for client action buttons (more reliable than inline handlers)
    document.addEventListener('click', (e) => {
        logToServer('click', `🖱️ Click detected on: ${e.target.tagName} ${e.target.className}`);
        
        const button = e.target.closest('button');
        if (!button) {
            logToServer('click', '🔍 No button found for click');
            return;
        }
        
        logToServer('click', `🔘 Button clicked - Classes: ${button.className} | Text: ${button.textContent.trim()}`);
        
        // Handle claim buttons
        if (button.classList.contains('btn-primary') && button.textContent.includes('Claim')) {
            logToServer('click', '🎯 CLAIM BUTTON DETECTED');
            e.preventDefault();
            const clientId = button.getAttribute('data-client-id') || button.closest('[data-client-id]')?.getAttribute('data-client-id');
            logToServer('click', `🔢 Client ID found: ${clientId}`);
            if (clientId) {
                try {
                    logToServer('debug', `🔧 Event delegation: Claiming client ${clientId}`);
                    ClientManager.claimClient(parseInt(clientId));
                } catch (error) {
                    logToServer('error', `❌ Error in claimClient for client ${clientId}`, error);
                }
            } else {
                logToServer('error', '❌ No client ID found for claim button');
            }
            return;
        }
        
        // Handle complete buttons
        if (button.classList.contains('btn-success') && button.textContent.includes('Complete')) {
            e.preventDefault();
            const clientId = button.getAttribute('data-client-id') || button.closest('[data-client-id]')?.getAttribute('data-client-id');
            if (clientId) {
                console.log('🔧 Event delegation: Completing client', clientId);
                ClientManager.completeClient(parseInt(clientId));
            }
            return;
        }
        
        // Handle Splashtop launch buttons
        if (button.classList.contains('btn-info') && button.querySelector('.bi-display')) {
            e.preventDefault();
            const clientId = button.getAttribute('data-client-id') || button.closest('[data-client-id]')?.getAttribute('data-client-id');
            if (clientId) {
                console.log('🔧 Event delegation: Launching Splashtop for client', clientId);
                ClientManager.launchSplashtop(parseInt(clientId));
            }
            return;
        }
    });
    
    // Handle dropdown menu items and other actions with data-action attributes
    document.addEventListener('click', (e) => {
        const actionElement = e.target.closest('[data-action]');
        if (actionElement) {
            const action = actionElement.getAttribute('data-action');
            const clientId = actionElement.getAttribute('data-client-id');
            
            logToServer('click', `🎯 DATA-ACTION DETECTED: ${action} for client ${clientId}`);
            e.preventDefault();
            
            if (clientId) {
                try {
                    switch (action) {
                        case 'release':
                            logToServer('debug', `🔧 Event delegation: Releasing client ${clientId}`);
                            ClientManager.releaseClient(parseInt(clientId));
                            break;
                        case 'setup-splashtop':
                            logToServer('debug', `🔧 Event delegation: Setting up Splashtop for client ${clientId}`);
                            ClientManager.showSplashtopSetupModal(parseInt(clientId), 'This client needs a Splashtop computer ID to enable remote sessions.');
                            break;
                        default:
                            logToServer('error', `❌ Unknown data-action: ${action}`);
                    }
                } catch (error) {
                    logToServer('error', `❌ Error handling data-action ${action} for client ${clientId}`, error);
                }
            } else {
                logToServer('error', `❌ No client ID found for data-action: ${action}`);
            }
            return;
        }
    });
    
    // Auto-refresh data every 30 seconds
    setInterval(refreshData, 30000);
});
