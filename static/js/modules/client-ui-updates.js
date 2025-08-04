/**
 * Client UI Updates Module
 * Handles DOM manipulation and UI feedback for client operations
 */

// Client UI Update Functions
function updateClaimedClientUI(clientId, data) {
    return ClientUIUpdates.updateClaimedClientUI(clientId, data);
}

function removeCompletedClientUI(clientId, data) {
    return ClientUIUpdates.removeCompletedClientUI(clientId, data);
}

function removeReleasedClientUI(clientId, data) {
    return ClientUIUpdates.removeReleasedClientUI(clientId, data);
}

const ClientUIUpdates = {
    // Update UI after claiming a client
    updateClaimedClientUI(clientId, data) {
        try {
            logToServer('debug', `🎨 Updating UI for claimed client ${clientId}`);
            
            // Find the client card
            const clientCard = document.querySelector(`[data-client-id="${clientId}"]`);
            if (!clientCard) {
                logToServer('warning', `⚠️ Client card not found for ID ${clientId}`);
                return;
            }
            
            // Update button from "Claim" to "Complete" or remove if moving to My Clients
            const claimButton = clientCard.querySelector('.btn-primary');
            if (claimButton && claimButton.textContent.includes('Claim')) {
                // Animate the button change
                claimButton.style.transition = 'all 0.3s ease';
                claimButton.classList.remove('btn-primary');
                claimButton.classList.add('btn-success');
                claimButton.innerHTML = '<i class="bi bi-check"></i> Claimed!';
                claimButton.disabled = true;
                
                // Fade out the card after a short delay
                setTimeout(() => {
                    clientCard.style.transition = 'opacity 0.5s ease';
                    clientCard.style.opacity = '0.5';
                }, 300);
            }
            
            // Update available clients count if it exists
            const countElement = document.querySelector('.available-clients-count');
            if (countElement) {
                const currentCount = parseInt(countElement.textContent) || 0;
                countElement.textContent = Math.max(0, currentCount - 1);
            }
            
            // Refresh page if needed for client updates
            if (window.location.pathname.includes('my-clients') || window.location.pathname.includes('available-clients')) {
                setTimeout(() => location.reload(), 500);
            }
            
        } catch (error) {
            logToServer('error', `❌ Error updating claimed client UI for ${clientId}`, error);
            // Fallback to page reload if dynamic update fails
            setTimeout(() => location.reload(), 500);
        }
    },
    
    // Remove completed client card from UI
    removeCompletedClientUI(clientId, data) {
        try {
            logToServer('debug', `🎨 Removing completed client ${clientId} from UI`);
            
            // Find the completed client card and remove it instantly
            const clientCard = document.querySelector(`[data-client-id="${clientId}"]`);
            if (clientCard) {
                // Animate removal
                clientCard.style.transition = 'all 0.3s ease';
                clientCard.style.transform = 'scale(0.8)';
                clientCard.style.opacity = '0';
                
                // Remove after animation
                setTimeout(() => {
                    clientCard.remove();
                }, 300);
                
                // Update client count if it exists
                const countElement = document.querySelector('.client-count, .my-clients-count');
                if (countElement) {
                    const currentCount = parseInt(countElement.textContent) || 0;
                    countElement.textContent = Math.max(0, currentCount - 1);
                }
                
                // Show completion animation
                this.showCompletionAnimation(clientCard);
            } else {
                logToServer('warning', `⚠️ Client card not found for completed client ${clientId}`);
            }
            
        } catch (error) {
            logToServer('error', `❌ Error removing completed client UI for ${clientId}`, error);
            // Fallback to page reload
            setTimeout(() => location.reload(), 500);
        }
    },
    
    // Remove released client card from UI
    removeReleasedClientUI(clientId, data) {
        try {
            logToServer('debug', `🎨 Removing released client ${clientId} from UI`);
            
            // Find the released client card
            const clientCard = document.querySelector(`[data-client-id="${clientId}"]`);
            if (clientCard) {
                // Animate removal with different style for release
                clientCard.style.transition = 'all 0.4s ease';
                clientCard.style.transform = 'translateX(-100%)';
                clientCard.style.opacity = '0';
                
                // Remove after animation
                setTimeout(() => {
                    clientCard.remove();
                }, 400);
                
                // Update client count if it exists
                const countElement = document.querySelector('.client-count, .my-clients-count');
                if (countElement) {
                    const currentCount = parseInt(countElement.textContent) || 0;
                    countElement.textContent = Math.max(0, currentCount - 1);
                }
            } else {
                logToServer('warning', `⚠️ Client card not found for released client ${clientId}`);
            }
            
        } catch (error) {
            logToServer('error', `❌ Error removing released client UI for ${clientId}`, error);
            // Fallback to page reload
            setTimeout(() => location.reload(), 500);
        }
    },
    
    // Show completion animation
    showCompletionAnimation(clientCard) {
        try {
            // Create a temporary success indicator
            const successIndicator = document.createElement('div');
            successIndicator.className = 'position-absolute top-50 start-50 translate-middle';
            successIndicator.innerHTML = '<i class="bi bi-check-circle-fill text-success" style="font-size: 3rem;"></i>';
            successIndicator.style.cssText = 'z-index: 1000; animation: fadeInOut 2s ease;';
            
            // Add CSS animation if not already present
            if (!document.getElementById('completionAnimationCSS')) {
                const style = document.createElement('style');
                style.id = 'completionAnimationCSS';
                style.textContent = `
                    @keyframes fadeInOut {
                        0% { opacity: 0; transform: translate(-50%, -50%) scale(0.5); }
                        50% { opacity: 1; transform: translate(-50%, -50%) scale(1.2); }
                        100% { opacity: 0; transform: translate(-50%, -50%) scale(1); }
                    }
                `;
                document.head.appendChild(style);
            }
            
            // Position relative to client card
            const cardRect = clientCard.getBoundingClientRect();
            successIndicator.style.position = 'fixed';
            successIndicator.style.left = cardRect.left + cardRect.width / 2 + 'px';
            successIndicator.style.top = cardRect.top + cardRect.height / 2 + 'px';
            successIndicator.style.transform = 'translate(-50%, -50%)';
            
            document.body.appendChild(successIndicator);
            
            // Remove after animation
            setTimeout(() => {
                if (successIndicator.parentNode) {
                    successIndicator.remove();
                }
            }, 2000);
            
        } catch (error) {
            logToServer('error', '❌ Error showing completion animation', error);
        }
    },
    
    // Update button states and visual feedback
    updateButtonState(button, state, text) {
        try {
            if (!button) return;
            
            const originalText = button.innerHTML;
            
            switch (state) {
                case 'loading':
                    button.disabled = true;
                    button.innerHTML = '<i class="bi bi-hourglass-split"></i> ' + (text || 'Processing...');
                    break;
                case 'success':
                    button.disabled = false;
                    button.innerHTML = '<i class="bi bi-check"></i> ' + (text || 'Success!');
                    setTimeout(() => {
                        button.innerHTML = originalText;
                    }, 2000);
                    break;
                case 'error':
                    button.disabled = false;
                    button.innerHTML = '<i class="bi bi-x"></i> ' + (text || 'Error');
                    setTimeout(() => {
                        button.innerHTML = originalText;
                    }, 3000);
                    break;
                default:
                    button.disabled = false;
                    button.innerHTML = text || originalText;
            }
            
        } catch (error) {
            logToServer('error', '❌ Error updating button state', error);
        }
    }
};

// Export for use in other modules
window.ClientUIUpdates = ClientUIUpdates;
