/**
 * Client Event Handlers Module
 * Handles event delegation and button handling for client operations
 */

const ClientEventHandlers = {
    // Initialize all event handlers
    initialize() {
        logToServer('debug', '🎯 Initializing client event handlers');
        
        // Event delegation for client action buttons (more reliable than inline handlers)
        document.addEventListener('click', this.handleButtonClicks.bind(this));
        
        // Handle dropdown menu items and other actions with data-action attributes
        document.addEventListener('click', this.handleDataActions.bind(this));
        
        logToServer('debug', '✅ Client event handlers initialized');
    },
    
    // Handle button clicks with event delegation
    handleButtonClicks(e) {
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
            if (clientId) {
                logToServer('debug', `🔧 Event delegation: Claiming client ${clientId}`);
                if (window.ClientManagerCore) {
                    window.ClientManagerCore.claimClient(parseInt(clientId));
                }
            }
            return;
        }
        
        // Handle complete buttons
        if (button.classList.contains('btn-success') && (button.textContent.includes('Complete') || button.textContent.includes('✓'))) {
            logToServer('click', '🎯 COMPLETE BUTTON DETECTED');
            e.preventDefault();
            const clientId = button.getAttribute('data-client-id') || button.closest('[data-client-id]')?.getAttribute('data-client-id');
            if (clientId) {
                logToServer('debug', `🔧 Event delegation: Completing client ${clientId}`);
                if (window.ClientManagerCore) {
                    window.ClientManagerCore.completeClient(parseInt(clientId));
                }
            }
            return;
        }
        
        // Handle Splashtop launch buttons
        if (button.classList.contains('btn-info') || button.classList.contains('splashtop-launch-btn')) {
            logToServer('click', '🎯 SPLASHTOP BUTTON DETECTED');
            e.preventDefault();
            const clientId = button.getAttribute('data-client-id') || button.closest('[data-client-id]')?.getAttribute('data-client-id');
            if (clientId) {
                logToServer('debug', `🔧 Event delegation: Launching Splashtop for client ${clientId}`);
                if (window.ClientSplashtop) {
                    window.ClientSplashtop.launchSplashtop(parseInt(clientId));
                }
            }
            return;
        }
    },
    
    // Handle data-action attributes
    handleDataActions(e) {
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
                            if (window.ClientManagerCore) {
                                window.ClientManagerCore.releaseClient(parseInt(clientId));
                            }
                            break;
                        case 'setup-splashtop':
                            logToServer('debug', `🔧 Event delegation: Setting up Splashtop for client ${clientId}`);
                            if (window.ClientSplashtop) {
                                window.ClientSplashtop.showSplashtopSetupModal(parseInt(clientId), 'This client needs a Splashtop computer ID to enable remote sessions.');
                            }
                            break;
                        case 'reassign':
                            logToServer('debug', `🔧 Event delegation: Reassigning client ${clientId}`);
                            this.handleReassignAction(parseInt(clientId), actionElement.getAttribute('data-client-name'));
                            break;
                        case 'complete':
                            logToServer('debug', `🔧 Event delegation: Completing client ${clientId}`);
                            if (window.ClientManagerCore) {
                                window.ClientManagerCore.completeClient(parseInt(clientId));
                            }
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
    },
    
    // Handle reassign action (if not handled by separate reassign module)
    handleReassignAction(clientId, clientName) {
        try {
            logToServer('debug', `🔄 Handling reassign for client ${clientId} (${clientName})`);
            
            // Check if reassign modal functionality exists
            if (window.openReassignModal) {
                window.openReassignModal(clientId, clientName);
            } else {
                // Fallback: simple prompt-based reassign
                const newAssignee = prompt(`Reassign "${clientName}" to which user?`);
                if (newAssignee && newAssignee.trim()) {
                    this.reassignClient(clientId, newAssignee.trim());
                }
            }
            
        } catch (error) {
            logToServer('error', `❌ Error handling reassign action for client ${clientId}`, error);
        }
    },
    
    // Simple reassign functionality
    async reassignClient(clientId, newAssignee) {
        try {
            logToServer('debug', `🔄 Reassigning client ${clientId} to ${newAssignee}`);
            
            const response = await fetch(`/api/clients/${clientId}/reassign`, {
                method: 'POST',
                credentials: 'include',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({
                    new_assignee: newAssignee
                })
            });
            
            const data = await response.json();
            
            if (data.success) {
                logToServer('success', `✅ Client ${clientId} reassigned to ${newAssignee}`);
                
                // Show success message
                if (window.ClientManagerCore) {
                    window.ClientManagerCore.showMessage(`✅ Client reassigned to ${newAssignee}!`, 'success');
                }
                
                // Remove client from current view
                if (window.ClientUIUpdates) {
                    window.ClientUIUpdates.removeReleasedClientUI(clientId, data);
                }
                
                // Refresh page after short delay
                setTimeout(() => location.reload(), 1500);
                
            } else {
                logToServer('error', `❌ Failed to reassign client ${clientId}: ${data.message}`);
                if (window.ClientManagerCore) {
                    window.ClientManagerCore.showMessage(`❌ Failed to reassign client: ${data.message}`, 'danger');
                }
            }
            
        } catch (error) {
            logToServer('error', `❌ Exception reassigning client ${clientId}`, error);
            if (window.ClientManagerCore) {
                window.ClientManagerCore.showMessage(`❌ Error reassigning client`, 'danger');
            }
        }
    }
};

// Export for use in other modules
window.ClientEventHandlers = ClientEventHandlers;
