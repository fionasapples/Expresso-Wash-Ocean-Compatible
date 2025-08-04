/**
 * Logging Module for Discord Wash Bot
 * Handles client-side logging and error reporting to server
 */

// Server-side logging function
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

// Initialize global error handler
function initializeErrorHandling() {
    window.addEventListener('error', (e) => {
        logToServer('error', `JavaScript Error: ${e.message}`, {
            filename: e.filename,
            lineno: e.lineno,
            stack: e.error ? e.error.stack : 'No stack trace'
        });
    });
}

// Export functions for use in other modules
window.logToServer = logToServer;
window.initializeErrorHandling = initializeErrorHandling;
