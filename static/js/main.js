/**
 * Main JavaScript for Discord Wash Bot Web App
 * Handles common functionality and utilities
 */

// Global app configuration
const WashBotApp = {
    apiBaseUrl: '/api',
    refreshInterval: 30000, // 30 seconds
    
    // Initialize the app
    init() {
        this.setupEventListeners();
        this.checkSession();
        this.startAutoRefresh();
    },
    
    // Set up global event listeners
    setupEventListeners() {
        // Handle form submissions with loading states
        document.addEventListener('submit', (e) => {
            const form = e.target;
            if (form.classList.contains('ajax-form')) {
                e.preventDefault();
                this.handleAjaxForm(form);
            }
        });
        
        // Handle AJAX button clicks
        document.addEventListener('click', (e) => {
            if (e.target.classList.contains('ajax-btn')) {
                e.preventDefault();
                this.handleAjaxButton(e.target);
            }
        });
        
        // Auto-dismiss alerts after 5 seconds
        setTimeout(() => {
            const alerts = document.querySelectorAll('.alert-dismissible');
            alerts.forEach(alert => {
                if (alert.querySelector('.btn-close')) {
                    alert.querySelector('.btn-close').click();
                }
            });
        }, 5000);
    },
    
    // Check if user session is still valid
    async checkSession() {
        try {
            const response = await fetch('/auth/check-session');
            const data = await response.json();
            
            if (!data.valid && window.location.pathname !== '/auth/login') {
                this.showAlert('Your session has expired. Please log in again.', 'warning');
                setTimeout(() => {
                    window.location.href = '/auth/login';
                }, 2000);
            }
        } catch (error) {
            console.error('Session check failed:', error);
        }
    },
    
    // Start auto-refresh for real-time updates
    startAutoRefresh() {
        if (window.location.pathname.includes('/dashboard/')) {
            setInterval(() => {
                this.refreshPageData();
            }, this.refreshInterval);
        }
    },
    
    // Refresh page data without full reload
    async refreshPageData() {
        // This will be implemented per page
        if (typeof refreshData === 'function') {
            refreshData();
        }
    },
    
    // Handle AJAX form submissions
    async handleAjaxForm(form) {
        const submitBtn = form.querySelector('button[type="submit"]');
        const originalText = submitBtn.innerHTML;
        
        try {
            this.setLoading(submitBtn, true);
            
            const formData = new FormData(form);
            const response = await fetch(form.action, {
                method: form.method,
                body: formData
            });
            
            const data = await response.json();
            
            if (data.success) {
                this.showAlert(data.message, 'success');
                if (data.redirect) {
                    window.location.href = data.redirect;
                }
            } else {
                this.showAlert(data.message, 'error');
            }
        } catch (error) {
            this.showAlert('An error occurred. Please try again.', 'error');
            console.error('Form submission error:', error);
        } finally {
            this.setLoading(submitBtn, false);
            submitBtn.innerHTML = originalText;
        }
    },
    
    // Handle AJAX button clicks
    async handleAjaxButton(button) {
        const originalText = button.innerHTML;
        
        try {
            this.setLoading(button, true);
            
            const url = button.dataset.url || button.href;
            const method = button.dataset.method || 'POST';
            
            const response = await fetch(url, {
                method: method,
                headers: {
                    'Content-Type': 'application/json'
                }
            });
            
            const data = await response.json();
            
            if (data.success) {
                this.showAlert(data.message, 'success');
                if (data.refresh) {
                    location.reload();
                }
            } else {
                this.showAlert(data.message, 'error');
            }
        } catch (error) {
            this.showAlert('An error occurred. Please try again.', 'error');
            console.error('Button click error:', error);
        } finally {
            this.setLoading(button, false);
            button.innerHTML = originalText;
        }
    },
    
    // Set loading state for elements
    setLoading(element, loading) {
        if (loading) {
            element.classList.add('loading');
            element.disabled = true;
        } else {
            element.classList.remove('loading');
            element.disabled = false;
        }
    },
    
    // Show alert messages
    showAlert(message, type = 'info') {
        const alertContainer = document.getElementById('alert-container') || this.createAlertContainer();
        
        const alertClass = type === 'error' ? 'danger' : type;
        const iconClass = this.getAlertIcon(type);
        
        const alertHtml = `
            <div class="alert alert-${alertClass} alert-dismissible fade show" role="alert">
                <i class="bi bi-${iconClass}"></i> ${message}
                <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
            </div>
        `;
        
        alertContainer.insertAdjacentHTML('beforeend', alertHtml);
        
        // Auto-dismiss after 5 seconds
        setTimeout(() => {
            const alert = alertContainer.lastElementChild;
            if (alert && alert.querySelector('.btn-close')) {
                alert.querySelector('.btn-close').click();
            }
        }, 5000);
    },
    
    // Create alert container if it doesn't exist
    createAlertContainer() {
        const container = document.createElement('div');
        container.id = 'alert-container';
        container.className = 'position-fixed top-0 end-0 p-3';
        container.style.zIndex = '9999';
        document.body.appendChild(container);
        return container;
    },
    
    // Get appropriate icon for alert type
    getAlertIcon(type) {
        const icons = {
            success: 'check-circle',
            error: 'exclamation-triangle',
            warning: 'exclamation-triangle',
            info: 'info-circle'
        };
        return icons[type] || 'info-circle';
    },
    
    // Utility: Format date/time
    formatDateTime(dateString) {
        const date = new Date(dateString);
        return date.toLocaleString();
    },
    
    // Utility: Debounce function
    debounce(func, wait) {
        let timeout;
        return function executedFunction(...args) {
            const later = () => {
                clearTimeout(timeout);
                func(...args);
            };
            clearTimeout(timeout);
            timeout = setTimeout(later, wait);
        };
    },
    
    // Utility: Confirm action
    async confirmAction(message, title = 'Confirm Action') {
        return new Promise((resolve) => {
            const modal = this.createConfirmModal(message, title, resolve);
            document.body.appendChild(modal);
            const bsModal = new bootstrap.Modal(modal);
            bsModal.show();
            
            modal.addEventListener('hidden.bs.modal', () => {
                modal.remove();
            });
        });
    },
    
    // Create confirmation modal
    createConfirmModal(message, title, callback) {
        const modal = document.createElement('div');
        modal.className = 'modal fade';
        modal.innerHTML = `
            <div class="modal-dialog">
                <div class="modal-content">
                    <div class="modal-header">
                        <h5 class="modal-title">${title}</h5>
                        <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
                    </div>
                    <div class="modal-body">
                        <p>${message}</p>
                    </div>
                    <div class="modal-footer">
                        <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">Cancel</button>
                        <button type="button" class="btn btn-primary confirm-btn">Confirm</button>
                    </div>
                </div>
            </div>
        `;
        
        modal.querySelector('.confirm-btn').addEventListener('click', () => {
            callback(true);
            bootstrap.Modal.getInstance(modal).hide();
        });
        
        modal.querySelector('.btn-secondary').addEventListener('click', () => {
            callback(false);
        });
        
        return modal;
    }
};

// Dark Mode Toggle Functionality
function toggleTheme() {
    const currentTheme = document.documentElement.getAttribute('data-theme');
    const newTheme = currentTheme === 'dark' ? 'light' : 'dark';
    
    // Set the new theme
    document.documentElement.setAttribute('data-theme', newTheme);
    
    // Update the icon
    const themeIcon = document.getElementById('theme-icon');
    if (themeIcon) {
        themeIcon.className = newTheme === 'dark' ? 'bi bi-sun-fill' : 'bi bi-moon-fill';
    }
    
    // Save theme preference to localStorage
    localStorage.setItem('theme', newTheme);
    
    // Show feedback
    const themeName = newTheme === 'dark' ? 'Dark' : 'Light';
    WashBotApp.showAlert(`Switched to ${themeName} mode`, 'success');
}

// Initialize theme on page load
function initializeTheme() {
    // Get saved theme or default to light
    const savedTheme = localStorage.getItem('theme') || 'light';
    
    // Apply the theme
    document.documentElement.setAttribute('data-theme', savedTheme);
    
    // Update the icon
    const themeIcon = document.getElementById('theme-icon');
    if (themeIcon) {
        themeIcon.className = savedTheme === 'dark' ? 'bi bi-sun-fill' : 'bi bi-moon-fill';
    }
}

// Credit Card Payment Notifications System
const CreditCardNotifications = {
    init() {
        this.loadNotifications();
        // Refresh notifications every 5 minutes
        setInterval(() => this.loadNotifications(), 5 * 60 * 1000);
    },

    async loadNotifications() {
        try {
            const response = await fetch('/api/dashboard-notifications');
            if (response.ok) {
                const data = await response.json();
                this.displayNotifications(data.notifications || []);
            } else if (response.status === 401) {
                // User not authenticated, skip notifications
                console.log('User not authenticated for notifications');
            } else {
                console.error('Failed to load credit card notifications:', response.status);
            }
        } catch (error) {
            console.error('Error loading credit card notifications:', error);
        }
    },

    displayNotifications(notifications) {
        const container = document.getElementById('credit-card-notifications');
        if (!container) return;

        // Clear existing notifications
        container.innerHTML = '';

        if (notifications.length === 0) {
            return; // No notifications to show
        }

        // Create notifications
        notifications.forEach(notification => {
            const notificationElement = this.createNotificationElement(notification);
            container.appendChild(notificationElement);
        });
    },

    createNotificationElement(notification) {
        const col = document.createElement('div');
        col.className = 'col-12 mb-2';

        const daysUntilDue = notification.days_until_due;
        let alertClass = 'alert-warning';
        let icon = 'bi-exclamation-triangle';
        let urgencyText = 'Payment Due Soon';

        if (daysUntilDue <= 1) {
            alertClass = 'alert-danger';
            icon = 'bi-exclamation-circle';
            urgencyText = 'Payment Due Tomorrow!';
        } else if (daysUntilDue <= 3) {
            alertClass = 'alert-warning';
            icon = 'bi-clock';
            urgencyText = 'Payment Due Soon';
        }

        col.innerHTML = `
            <div class="alert ${alertClass} alert-dismissible fade show d-flex align-items-center" role="alert">
                <i class="${icon} me-3" style="font-size: 1.2rem;"></i>
                <div class="flex-grow-1">
                    <strong>${urgencyText}:</strong> 
                    <span class="fw-bold">${notification.client_name}</span> 
                    (${notification.bank_name}) payment due on 
                    <strong>${this.formatDate(notification.payment_due_date)}</strong>
                    <small class="text-muted d-block">Due in ${daysUntilDue} day${daysUntilDue !== 1 ? 's' : ''}</small>
                </div>
                <button type="button" class="btn btn-sm btn-success me-2" 
                        onclick="CreditCardNotifications.completePayment(${notification.client_id}, '${notification.client_name}')">
                    <i class="bi bi-check-circle"></i> Complete
                </button>
                <button type="button" class="btn-close" data-bs-dismiss="alert" aria-label="Close"></button>
            </div>
        `;

        return col;
    },

    async completePayment(clientId, clientName) {
        if (!confirm(`Mark payment as completed for ${clientName}?`)) {
            return;
        }

        try {
            // Find the reminder ID for this client
            const remindersResponse = await fetch('/api/payment-reminders');
            if (!remindersResponse.ok) {
                throw new Error('Failed to get payment reminders');
            }

            const remindersData = await remindersResponse.json();
            const reminder = remindersData.reminders.find(r => r.client_id === clientId);

            if (!reminder) {
                WashBotApp.showAlert('Payment reminder not found', 'error');
                return;
            }

            // Complete the payment reminder
            const response = await fetch(`/api/payment-reminders/${reminder.id}/complete`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                }
            });

            if (response.ok) {
                WashBotApp.showAlert(`Payment completed for ${clientName}`, 'success');
                // Reload notifications to remove the completed one
                this.loadNotifications();
            } else {
                const errorData = await response.json();
                WashBotApp.showAlert(errorData.error || 'Failed to complete payment', 'error');
            }
        } catch (error) {
            console.error('Error completing payment:', error);
            WashBotApp.showAlert('Error completing payment', 'error');
        }
    },

    formatDate(dateString) {
        const date = new Date(dateString);
        return date.toLocaleDateString('en-US', {
            weekday: 'short',
            year: 'numeric',
            month: 'short',
            day: 'numeric'
        });
    }
};

// Initialize app when DOM is loaded
document.addEventListener('DOMContentLoaded', () => {
    // Initialize theme first (before other UI elements)
    initializeTheme();
    
    // Initialize main app
    WashBotApp.init();
    
    // Initialize Credit Card Notifications (only on dashboard)
    if (document.getElementById('credit-card-notifications')) {
        CreditCardNotifications.init();
        console.log('💳 Credit Card Notifications initialized');
    }
    
    // Log successful initialization
    console.log('🚀 Discord Wash Bot Web App initialized successfully');
});

// Export for use in other scripts
window.WashBotApp = WashBotApp;
