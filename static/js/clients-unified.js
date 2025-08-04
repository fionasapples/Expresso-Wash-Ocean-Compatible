/**
 * Clients Unified - Main Coordinator
 * Orchestrates all modular client management components
 * Replaces the monolithic clients.js file
 */

// Initialize all client management modules when DOM is ready
document.addEventListener('DOMContentLoaded', () => {
    logToServer('debug', '🚀 CLIENTS-UNIFIED.JS LOADED - DOMContentLoaded fired');
    
    // Initialize error handling first
    if (window.initializeErrorHandling) {
        window.initializeErrorHandling();
    }
    
    // Initialize event handlers
    if (window.ClientEventHandlers) {
        window.ClientEventHandlers.initialize();
    }
    
    // Initialize data refresh
    if (window.ClientDataRefresh) {
        window.ClientDataRefresh.initialize();
    }
    
    // Bind global functions for template use (backward compatibility)
    if (window.ClientManagerCore) {
        window.claimClient = window.ClientManagerCore.claimClient.bind(window.ClientManagerCore);
        window.completeClient = window.ClientManagerCore.completeClient.bind(window.ClientManagerCore);
        window.releaseClient = window.ClientManagerCore.releaseClient.bind(window.ClientManagerCore);
    }
    
    if (window.ClientSplashtop) {
        window.launchSplashtop = window.ClientSplashtop.launchSplashtop.bind(window.ClientSplashtop);
        window.showSplashtopSetupModal = window.ClientSplashtop.showSplashtopSetupModal.bind(window.ClientSplashtop);
    }
    
    // Legacy compatibility: refreshData function
    window.refreshData = () => {
        if (window.ClientDataRefresh) {
            window.ClientDataRefresh.manualRefresh();
        }
    };
    
    logToServer('success', '✅ All client management modules initialized successfully');
});
