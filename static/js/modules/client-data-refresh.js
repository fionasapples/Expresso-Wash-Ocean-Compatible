/**
 * Client Data Refresh Module
 * Handles auto-refresh and data synchronization for client pages
 */

const ClientDataRefresh = {
    // Auto-refresh interval (30 seconds)
    refreshInterval: 30000,
    intervalId: null,
    
    // Initialize auto-refresh functionality
    initialize() {
        logToServer('debug', '🔄 Initializing client data refresh');
        
        // Start auto-refresh
        this.startAutoRefresh();
        
        logToServer('debug', '✅ Client data refresh initialized');
    },
    
    // Start auto-refresh timer
    startAutoRefresh() {
        if (this.intervalId) {
            clearInterval(this.intervalId);
        }
        
        this.intervalId = setInterval(() => {
            this.refreshData();
        }, this.refreshInterval);
        
        logToServer('debug', `🔄 Auto-refresh started (${this.refreshInterval / 1000}s interval)`);
    },
    
    // Stop auto-refresh timer
    stopAutoRefresh() {
        if (this.intervalId) {
            clearInterval(this.intervalId);
            this.intervalId = null;
            logToServer('debug', '🛑 Auto-refresh stopped');
        }
    },
    
    // Refresh data based on current page
    async refreshData() {
        try {
            const path = window.location.pathname;
            logToServer('debug', `🔄 Refreshing data for path: ${path}`);
            
            if (path.includes('/available-clients')) {
                await this.refreshAvailableClients();
            } else if (path.includes('/my-clients')) {
                // My clients data refresh is now handled by modular JavaScript
                logToServer('debug', 'My clients page - using modular refresh');
            } else {
                logToServer('debug', `🔄 No specific refresh handler for path: ${path}`);
            }
            
        } catch (error) {
            logToServer('error', '❌ Data refresh error', error);
        }
    },
    
    // Refresh available clients data
    async refreshAvailableClients() {
        try {
            logToServer('debug', '🔄 Refreshing available clients data');
            
            const response = await fetch('/api/clients/available', {
                credentials: 'include'
            });
            const data = await response.json();
            
            if (data.success) {
                // Update the page with new data (simplified refresh for now)
                logToServer('debug', '✅ Available clients refreshed');
                
                // Could implement more sophisticated UI updates here
                // For now, we rely on the existing page structure
                
            } else {
                logToServer('warning', `⚠️ Failed to refresh available clients: ${data.message}`);
            }
            
        } catch (error) {
            logToServer('error', '❌ Error refreshing available clients', error);
        }
    },
    
    // Manual refresh trigger
    async manualRefresh() {
        logToServer('debug', '🔄 Manual refresh triggered');
        await this.refreshData();
    },
    
    // Update refresh interval
    setRefreshInterval(intervalMs) {
        this.refreshInterval = intervalMs;
        logToServer('debug', `🔄 Refresh interval updated to ${intervalMs / 1000}s`);
        
        // Restart with new interval
        this.startAutoRefresh();
    }
};

// Export for use in other modules
window.ClientDataRefresh = ClientDataRefresh;
