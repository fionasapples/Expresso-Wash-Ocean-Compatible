/**
 * Splashtop JavaScript Module
 * Handles Splashtop session launching functionality
 */

// Initialize Splashtop functionality when DOM is loaded
document.addEventListener('DOMContentLoaded', function() {
    initializeSplashtopActions();
});

function initializeSplashtopActions() {
    // Splashtop launch button event listeners using event delegation
    document.addEventListener('click', function(e) {
        if (e.target.closest('.splashtop-launch-btn')) {
            const button = e.target.closest('.splashtop-launch-btn');
            const clientId = button.dataset.clientId;
            const clientName = button.dataset.clientName;
            launchSplashtopSession(clientId, clientName, button);
        }
    });
}

// Splashtop session launch function
function launchSplashtopSession(clientId, clientName, button) {
    console.log(`🖥️ Launching Splashtop session for client ${clientId} (${clientName})`);
    
    // Disable button and show loading state
    const originalHtml = button.innerHTML;
    button.disabled = true;
    button.innerHTML = '<i class="bi bi-hourglass-split"></i>';
    
    fetch(`/api/splashtop/launch-session/${clientId}`, {
        method: 'POST',
        credentials: 'include',
        headers: {
            'Content-Type': 'application/json'
        }
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            console.log(`✅ Splashtop session URL received: ${data.session_url}`);
            
            // Open Splashtop session in new tab
            window.open(data.session_url, '_blank');
            
            showSplashtopMessage(
                `🖥️ Splashtop session launched for ${clientName}!`, 
                'success'
            );
        } else {
            console.error(`❌ Splashtop launch failed: ${data.message}`);
            showSplashtopMessage(
                `❌ Failed to launch Splashtop session: ${data.message}`, 
                'danger'
            );
        }
    })
    .catch(error => {
        console.error('❌ Splashtop launch error:', error);
        showSplashtopMessage(
            `❌ Error launching Splashtop session for ${clientName}`, 
            'danger'
        );
    })
    .finally(() => {
        // Restore button state
        button.disabled = false;
        button.innerHTML = originalHtml;
    });
}

function showSplashtopMessage(message, type = 'info') {
    // Try to use existing time tracking messages container first
    let container = document.getElementById('timeTrackingMessages');
    
    // If not found, create a new container for Splashtop messages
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
