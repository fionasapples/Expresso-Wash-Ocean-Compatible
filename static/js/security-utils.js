/**
 * XSS Security Utilities for Discord Wash Bot
 * Provides secure methods for DOM manipulation and data handling
 */

class SecurityUtils {
    /**
     * Escape HTML characters to prevent XSS
     * @param {string} text - Text to escape
     * @returns {string} - Escaped text
     */
    static escapeHtml(text) {
        if (typeof text !== 'string') {
            return text;
        }
        
        const div = document.createElement('div');
        div.textContent = text;
        return div.innerHTML;
    }

    /**
     * Escape single quotes for use in JavaScript strings
     * @param {string} text - Text to escape
     * @returns {string} - Escaped text
     */
    static escapeJsString(text) {
        if (typeof text !== 'string') {
            return text;
        }
        
        return text.replace(/'/g, "\\'").replace(/"/g, '\\"').replace(/\n/g, '\\n').replace(/\r/g, '\\r');
    }

    /**
     * Safely set text content (prevents XSS)
     * @param {HTMLElement} element - Target element
     * @param {string} text - Text to set
     */
    static setTextContent(element, text) {
        if (element && typeof text === 'string') {
            element.textContent = text;
        }
    }

    /**
     * Safely set HTML content with escaping
     * @param {HTMLElement} element - Target element
     * @param {string} html - HTML to set (will be escaped)
     */
    static setSafeHtml(element, html) {
        if (element && typeof html === 'string') {
            element.innerHTML = this.escapeHtml(html);
        }
    }

    /**
     * Create a DOM element safely with escaped content
     * @param {string} tagName - Element tag name
     * @param {string} textContent - Text content (will be escaped)
     * @param {Object} attributes - Element attributes
     * @returns {HTMLElement} - Created element
     */
    static createElement(tagName, textContent = '', attributes = {}) {
        const element = document.createElement(tagName);
        
        if (textContent) {
            element.textContent = textContent;
        }
        
        for (const [key, value] of Object.entries(attributes)) {
            if (key === 'onclick' || key.startsWith('on')) {
                // Don't allow inline event handlers - use addEventListener instead
                console.warn('Inline event handlers are not allowed for security. Use addEventListener instead.');
                continue;
            }
            element.setAttribute(key, this.escapeHtml(String(value)));
        }
        
        return element;
    }

    /**
     * Safely append HTML content to an element
     * @param {HTMLElement} parent - Parent element
     * @param {string} html - HTML content (will be escaped)
     */
    static appendSafeHtml(parent, html) {
        if (parent && typeof html === 'string') {
            const tempDiv = document.createElement('div');
            tempDiv.innerHTML = this.escapeHtml(html);
            
            while (tempDiv.firstChild) {
                parent.appendChild(tempDiv.firstChild);
            }
        }
    }

    /**
     * Create a secure table row with client data
     * @param {Object} client - Client data object
     * @returns {HTMLTableRowElement} - Secure table row
     */
    static createClientRow(client) {
        const row = document.createElement('tr');
        
        // Name cell
        const nameCell = document.createElement('td');
        const nameStrong = document.createElement('strong');
        nameStrong.textContent = client.full_name || 'N/A';
        const idDiv = document.createElement('div');
        idDiv.className = 'small text-muted';
        idDiv.textContent = `ID: ${client.id || 'N/A'}`;
        nameCell.appendChild(nameStrong);
        nameCell.appendChild(idDiv);
        
        // Type cell
        const typeCell = document.createElement('td');
        const typeBadge = document.createElement('span');
        typeBadge.className = `badge bg-${client.client_type === 'premium' ? 'success' : 'secondary'}`;
        typeBadge.textContent = client.client_type || 'standard';
        typeCell.appendChild(typeBadge);
        
        // Splashtop cell
        const splashtopCell = document.createElement('td');
        if (client.splashtop_url) {
            const splashtopLink = document.createElement('a');
            splashtopLink.href = client.splashtop_url;
            splashtopLink.target = '_blank';
            splashtopLink.className = 'btn btn-sm btn-outline-primary';
            splashtopLink.innerHTML = '<i class="bi bi-link-45deg"></i> Connect';
            splashtopCell.appendChild(splashtopLink);
        } else {
            splashtopCell.textContent = 'N/A';
        }
        
        // Credit card cell
        const creditCell = document.createElement('td');
        if (client.credit_card_last_four) {
            creditCell.innerHTML = `<span class="badge bg-info">****${this.escapeHtml(client.credit_card_last_four)}</span>`;
        } else {
            creditCell.textContent = 'N/A';
        }
        
        // Actions cell
        const actionsCell = document.createElement('td');
        const btnGroup = document.createElement('div');
        btnGroup.className = 'btn-group btn-group-sm';
        
        // Edit button
        const editBtn = document.createElement('button');
        editBtn.className = 'btn btn-outline-warning';
        editBtn.title = 'Edit';
        editBtn.innerHTML = '<i class="bi bi-pencil"></i>';
        editBtn.addEventListener('click', () => editClient(client.id));
        
        // Delete button
        const deleteBtn = document.createElement('button');
        deleteBtn.className = 'btn btn-outline-danger';
        deleteBtn.title = 'Delete';
        deleteBtn.innerHTML = '<i class="bi bi-trash"></i>';
        deleteBtn.addEventListener('click', () => deleteClient(client.id, client.full_name));
        
        btnGroup.appendChild(editBtn);
        btnGroup.appendChild(deleteBtn);
        actionsCell.appendChild(btnGroup);
        
        // Append all cells
        row.appendChild(nameCell);
        row.appendChild(typeCell);
        row.appendChild(splashtopCell);
        row.appendChild(creditCell);
        row.appendChild(actionsCell);
        
        return row;
    }

    /**
     * Validate and sanitize input data
     * @param {string} input - Input to validate
     * @param {string} type - Type of validation (email, name, url, etc.)
     * @returns {Object} - {isValid: boolean, sanitized: string, error: string}
     */
    static validateInput(input, type = 'text') {
        if (typeof input !== 'string') {
            return { isValid: false, sanitized: '', error: 'Input must be a string' };
        }

        let sanitized = input.trim();
        
        switch (type) {
            case 'email':
                const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
                return {
                    isValid: emailRegex.test(sanitized),
                    sanitized: this.escapeHtml(sanitized),
                    error: emailRegex.test(sanitized) ? '' : 'Invalid email format'
                };
                
            case 'name':
                // Allow letters, spaces, hyphens, apostrophes
                const nameRegex = /^[a-zA-Z\s\-']+$/;
                return {
                    isValid: nameRegex.test(sanitized) && sanitized.length <= 100,
                    sanitized: this.escapeHtml(sanitized),
                    error: nameRegex.test(sanitized) ? 
                        (sanitized.length <= 100 ? '' : 'Name too long') : 
                        'Name contains invalid characters'
                };
                
            case 'url':
                try {
                    new URL(sanitized);
                    return {
                        isValid: true,
                        sanitized: this.escapeHtml(sanitized),
                        error: ''
                    };
                } catch {
                    return {
                        isValid: false,
                        sanitized: this.escapeHtml(sanitized),
                        error: 'Invalid URL format'
                    };
                }
                
            default:
                return {
                    isValid: sanitized.length <= 1000, // General length limit
                    sanitized: this.escapeHtml(sanitized),
                    error: sanitized.length <= 1000 ? '' : 'Input too long'
                };
        }
    }
}

// Make SecurityUtils available globally
window.SecurityUtils = SecurityUtils;
