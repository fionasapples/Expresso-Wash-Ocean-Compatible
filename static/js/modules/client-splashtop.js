/**
 * Client Splashtop Integration Module
 * Handles Splashtop setup and launch functionality
 */

// Splashtop Functions
function launchSplashtop(clientId) {
    return ClientSplashtop.launchSplashtop(clientId);
}

function showSplashtopSetupModal(clientId, message) {
    return ClientSplashtop.showSplashtopSetupModal(clientId, message);
}

const ClientSplashtop = {
    // Launch Splashtop session for a client
    async launchSplashtop(clientId) {
        try {
            logToServer('debug', `🖥️ Attempting to launch Splashtop for client ${clientId}`);
            
            const response = await fetch(`/api/splashtop/launch-session/${clientId}`, {
                method: 'POST',
                credentials: 'include',
                headers: {
                    'Content-Type': 'application/json'
                }
            });
            
            const data = await response.json();
            logToServer('debug', `📡 Splashtop launch response for client ${clientId}:`, data);
            
            if (data.success) {
                logToServer('success', `✅ Splashtop session ready for client ${clientId}: ${data.session_url}`);
                
                // Open Splashtop session in new tab
                window.open(data.session_url, '_blank');
                
                // Show success message
                this.showSplashtopMessage(`🖥️ Splashtop session launched for ${data.client_name}!`, 'success');
                
                return { success: true, data: data };
            } else {
                logToServer('error', `❌ Failed to launch Splashtop for client ${clientId}: ${data.message}`);
                
                if (data.needs_setup) {
                    // Show setup modal if Splashtop needs configuration
                    this.showSplashtopSetupModal(clientId, data.message);
                } else {
                    this.showSplashtopMessage(`❌ Failed to launch Splashtop: ${data.message}`, 'danger');
                }
                
                return { success: false, error: data.message, needs_setup: data.needs_setup };
            }
            
        } catch (error) {
            logToServer('error', `❌ Exception launching Splashtop for client ${clientId}`, error);
            this.showSplashtopMessage(`❌ Error launching Splashtop session`, 'danger');
            return { success: false, error: error.message };
        }
    },

    // Show Splashtop setup modal
    showSplashtopSetupModal(clientId, message) {
        logToServer('debug', `🔧 Showing Splashtop setup modal for client ${clientId}`);
        
        // Create modal HTML
        const modalHTML = `
            <div class="modal fade" id="splashtopSetupModal" tabindex="-1">
                <div class="modal-dialog">
                    <div class="modal-content">
                        <div class="modal-header">
                            <h5 class="modal-title">Setup Splashtop Access</h5>
                            <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
                        </div>
                        <div class="modal-body">
                            <p>${message}</p>
                            <div class="mb-3">
                                <label for="splashtopUrl" class="form-label">Splashtop Session URL</label>
                                <input type="url" class="form-control" id="splashtopUrl" 
                                       placeholder="https://..." required>
                                <div class="form-text">Enter the complete Splashtop session URL for this client.</div>
                            </div>
                        </div>
                        <div class="modal-footer">
                            <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">Cancel</button>
                            <button type="button" class="btn btn-primary" onclick="ClientSplashtop.saveSplashtopSetup(${clientId})">
                                Save & Launch
                            </button>
                        </div>
                    </div>
                </div>
            </div>
        `;
        
        // Remove existing modal if present
        const existingModal = document.getElementById('splashtopSetupModal');
        if (existingModal) {
            existingModal.remove();
        }
        
        // Add modal to page
        document.body.insertAdjacentHTML('beforeend', modalHTML);
        
        // Show modal
        const modal = new bootstrap.Modal(document.getElementById('splashtopSetupModal'));
        modal.show();
    },

    // Save Splashtop setup and launch session
    async saveSplashtopSetup(clientId) {
        try {
            const splashtopUrl = document.getElementById('splashtopUrl').value.trim();
            
            if (!splashtopUrl) {
                this.showSplashtopMessage('❌ Please enter a valid Splashtop URL', 'warning');
                return;
            }
            
            logToServer('debug', `🔧 Saving Splashtop setup for client ${clientId}: ${splashtopUrl}`);
            
            const response = await fetch(`/api/clients/${clientId}/setup-splashtop`, {
                method: 'POST',
                credentials: 'include',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({
                    splashtop_url: splashtopUrl
                })
            });
            
            const data = await response.json();
            
            if (data.success) {
                logToServer('success', `✅ Splashtop setup saved for client ${clientId}`);
                
                // Close modal
                const modal = bootstrap.Modal.getInstance(document.getElementById('splashtopSetupModal'));
                modal.hide();
                
                // Show success message
                this.showSplashtopMessage('✅ Splashtop setup saved successfully!', 'success');
                
                // Launch session immediately
                setTimeout(() => {
                    window.open(splashtopUrl, '_blank');
                }, 1000);
                
                // Refresh page to show new Splashtop button
                setTimeout(() => location.reload(), 2000);
                
                return { success: true, data: data };
            } else {
                logToServer('error', `❌ Failed to save Splashtop setup for client ${clientId}: ${data.message}`);
                this.showSplashtopMessage(`❌ Failed to save setup: ${data.message}`, 'danger');
                return { success: false, error: data.message };
            }
            
        } catch (error) {
            logToServer('error', `❌ Exception saving Splashtop setup for client ${clientId}`, error);
            this.showSplashtopMessage(`❌ Error saving Splashtop setup`, 'danger');
            return { success: false, error: error.message };
        }
    },

    // Show Splashtop-specific feedback message
    showSplashtopMessage(message, type = 'info') {
        // Create or get message container
        let container = document.getElementById('splashtopMessages');
        if (!container) {
            container = document.createElement('div');
            container.id = 'splashtopMessages';
            container.className = 'position-fixed top-0 start-50 translate-middle-x';
            container.style.cssText = 'z-index: 9999; margin-top: 100px;';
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
window.ClientSplashtop = ClientSplashtop;
