/**
 * Client Manager Core Module
 * Handles core client operations: claim, complete, release
 */

// Client Manager Core Functions
function claimClient(clientId) {
    return ClientManagerCore.claimClient(clientId);
}

function completeClient(clientId) {
    return ClientManagerCore.completeClient(clientId);
}

function releaseClient(clientId) {
    return ClientManagerCore.releaseClient(clientId);
}

const ClientManagerCore = {
    // Claim a client with automatic Splashtop assignment
    async claimClient(clientId) {
        try {
            logToServer('debug', `🎯 Attempting to claim client ${clientId}`);
            
            const response = await fetch(`/api/clients/${clientId}/claim`, {
                method: 'POST',
                credentials: 'include',
                headers: {
                    'Content-Type': 'application/json'
                }
            });
            
            const data = await response.json();
            logToServer('debug', `📡 Claim response for client ${clientId}:`, data);
            
            if (data.success) {
                logToServer('success', `✅ Successfully claimed client ${clientId}: ${data.message}`);
                
                // Update UI immediately
                if (window.ClientUIUpdates) {
                    window.ClientUIUpdates.updateClaimedClientUI(clientId, data);
                }
                
                // Show success message
                this.showMessage(`✅ Client claimed successfully! ${data.message}`, 'success');
                
                return { success: true, data: data };
            } else {
                logToServer('error', `❌ Failed to claim client ${clientId}: ${data.message}`);
                this.showMessage(`❌ Failed to claim client: ${data.message}`, 'danger');
                return { success: false, error: data.message };
            }
            
        } catch (error) {
            logToServer('error', `❌ Exception claiming client ${clientId}`, error);
            this.showMessage(`❌ Error claiming client: ${error.message}`, 'danger');
            return { success: false, error: error.message };
        }
    },

    // Complete a client
    async completeClient(clientId) {
        try {
            logToServer('debug', `🎯 Attempting to complete client ${clientId}`);
            
            const response = await fetch(`/api/clients/${clientId}/complete`, {
                method: 'POST',
                credentials: 'include',
                headers: {
                    'Content-Type': 'application/json'
                }
            });
            
            const data = await response.json();
            logToServer('debug', `📡 Complete response for client ${clientId}:`, data);
            
            if (data.success) {
                logToServer('success', `✅ Successfully completed client ${clientId}: ${data.message}`);
                
                // Update UI immediately
                if (window.ClientUIUpdates) {
                    window.ClientUIUpdates.removeCompletedClientUI(clientId, data);
                }
                
                // Show success message
                this.showMessage(`✅ Client completed successfully! ${data.message}`, 'success');
                
                return { success: true, data: data };
            } else {
                logToServer('error', `❌ Failed to complete client ${clientId}: ${data.message}`);
                this.showMessage(`❌ Failed to complete client: ${data.message}`, 'danger');
                return { success: false, error: data.message };
            }
            
        } catch (error) {
            logToServer('error', `❌ Exception completing client ${clientId}`, error);
            this.showMessage(`❌ Error completing client: ${error.message}`, 'danger');
            return { success: false, error: error.message };
        }
    },

    // Release a client
    async releaseClient(clientId) {
        try {
            logToServer('debug', `🎯 Attempting to release client ${clientId}`);
            
            const response = await fetch(`/api/clients/${clientId}/release`, {
                method: 'POST',
                credentials: 'include',
                headers: {
                    'Content-Type': 'application/json'
                }
            });
            
            const data = await response.json();
            logToServer('debug', `📡 Release response for client ${clientId}:`, data);
            
            if (data.success) {
                logToServer('success', `✅ Successfully released client ${clientId}: ${data.message}`);
                
                // Update UI immediately
                if (window.ClientUIUpdates) {
                    window.ClientUIUpdates.removeReleasedClientUI(clientId, data);
                }
                
                // Show success message
                this.showMessage(`✅ Client released successfully! ${data.message}`, 'success');
                
                return { success: true, data: data };
            } else {
                logToServer('error', `❌ Failed to release client ${clientId}: ${data.message}`);
                this.showMessage(`❌ Failed to release client: ${data.message}`, 'danger');
                return { success: false, error: data.message };
            }
            
        } catch (error) {
            logToServer('error', `❌ Exception releasing client ${clientId}`, error);
            this.showMessage(`❌ Error releasing client: ${error.message}`, 'danger');
            return { success: false, error: error.message };
        }
    },

    // Show user feedback message
    showMessage(message, type = 'info') {
        // Create or get message container
        let container = document.getElementById('clientMessages');
        if (!container) {
            container = document.createElement('div');
            container.id = 'clientMessages';
            container.className = 'position-fixed top-0 start-50 translate-middle-x';
            container.style.cssText = 'z-index: 9999; margin-top: 20px;';
            document.body.appendChild(container);
        }
        
        const alertDiv = document.createElement('div');
        alertDiv.className = `alert alert-${type} alert-dismissible fade show`;
        alertDiv.innerHTML = `
            ${message}
            <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
        `;
        
        container.appendChild(alertDiv);
        
        // Auto-dismiss after 5 seconds
        setTimeout(() => {
            if (alertDiv.parentNode) {
                alertDiv.remove();
            }
        }, 5000);
    }
};

// Export for use in other modules
window.ClientManagerCore = ClientManagerCore;
