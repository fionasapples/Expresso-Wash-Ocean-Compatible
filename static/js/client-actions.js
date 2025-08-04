/**
 * Client Actions JavaScript Module
 * Handles client management actions: reassign, complete, setup
 */

// Global variables for client actions
let selectedClientId = null;
let selectedClientName = null;

// Initialize client actions when DOM is loaded
document.addEventListener('DOMContentLoaded', function() {
    initializeClientActions();
});

function initializeClientActions() {
    // Event delegation for client action buttons
    document.addEventListener('click', function(e) {
        const actionLink = e.target.closest('[data-action]');
        if (actionLink) {
            e.preventDefault();
            const action = actionLink.dataset.action;
            const clientId = actionLink.dataset.clientId;
            const clientName = actionLink.dataset.clientName;
            
            handleClientAction(action, clientId, clientName);
        }
    });
}

function handleClientAction(action, clientId, clientName) {
    switch(action) {
        case 'reassign':
            openReassignModal(clientId, clientName);
            break;
        case 'complete':
            completeClient(clientId, clientName);
            break;
        case 'setup-splashtop':
            setupSplashtop(clientId, clientName);
            break;
        default:
            console.warn('Unknown client action:', action);
    }
}

function openReassignModal(clientId, clientName) {
    selectedClientId = clientId;
    selectedClientName = clientName;
    
    document.getElementById('reassignClientName').textContent = clientName;
    document.getElementById('newAssignee').value = '';
    
    const modal = new bootstrap.Modal(document.getElementById('reassignModal'));
    modal.show();
}

function confirmReassign() {
    const newAssignee = document.getElementById('newAssignee').value.trim();
    
    if (!newAssignee) {
        alert('Please enter a new assignee username.');
        return;
    }
    
    if (!selectedClientId) {
        alert('No client selected for reassignment.');
        return;
    }
    
    console.log(`🔄 Reassigning client ${selectedClientId} (${selectedClientName}) to ${newAssignee}`);
    
    fetch(`/api/clients/${selectedClientId}/reassign`, {
        method: 'POST',
        credentials: 'include',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify({
            new_assignee: newAssignee
        })
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            showMessage(`✅ Client ${selectedClientName} reassigned to ${newAssignee}!`, 'success');
            
            // Remove client card from current view
            const clientCard = document.querySelector(`[data-client-id="${selectedClientId}"]`);
            if (clientCard) {
                clientCard.remove();
            }
            
            // Close modal
            const modal = bootstrap.Modal.getInstance(document.getElementById('reassignModal'));
            modal.hide();
            
            // Refresh page after short delay
            setTimeout(() => location.reload(), 1500);
        } else {
            showMessage(`❌ Failed to reassign client: ${data.message}`, 'danger');
        }
    })
    .catch(error => {
        console.error('❌ Reassign error:', error);
        showMessage(`❌ Error reassigning client ${selectedClientName}`, 'danger');
    });
}

function completeClient(clientId, clientName) {
    if (!confirm(`Are you sure you want to mark "${clientName}" as complete? This will remove the client from your list.`)) {
        return;
    }
    
    console.log(`✅ Completing client ${clientId} (${clientName})`);
    
    fetch(`/api/clients/${clientId}/complete`, {
        method: 'POST',
        credentials: 'include',
        headers: {
            'Content-Type': 'application/json'
        }
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            showMessage(`✅ Client ${clientName} marked as complete!`, 'success');
            
            // Remove client card from current view
            const clientCard = document.querySelector(`[data-client-id="${clientId}"]`);
            if (clientCard) {
                clientCard.remove();
            }
            
            // Refresh page after short delay
            setTimeout(() => location.reload(), 1500);
        } else {
            showMessage(`❌ Failed to complete client: ${data.message}`, 'danger');
        }
    })
    .catch(error => {
        console.error('❌ Complete error:', error);
        showMessage(`❌ Error completing client ${clientName}`, 'danger');
    });
}

function setupSplashtop(clientId, clientName) {
    const splashtopUrl = prompt(`Enter Splashtop URL for ${clientName}:`);
    
    if (!splashtopUrl) {
        return;
    }
    
    console.log(`🖥️ Setting up Splashtop for client ${clientId} (${clientName})`);
    
    fetch(`/api/clients/${clientId}/setup-splashtop`, {
        method: 'POST',
        credentials: 'include',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify({
            splashtop_url: splashtopUrl
        })
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            showMessage(`🖥️ Splashtop setup complete for ${clientName}!`, 'success');
            
            // Refresh page to show new Splashtop button
            setTimeout(() => location.reload(), 1500);
        } else {
            showMessage(`❌ Failed to setup Splashtop: ${data.message}`, 'danger');
        }
    })
    .catch(error => {
        console.error('❌ Splashtop setup error:', error);
        showMessage(`❌ Error setting up Splashtop for ${clientName}`, 'danger');
    });
}

function showMessage(message, type = 'info') {
    // Create message container if it doesn't exist
    let container = document.getElementById('clientActionMessages');
    if (!container) {
        container = document.createElement('div');
        container.id = 'clientActionMessages';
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
