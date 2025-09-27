/**
* ErrorHandler - Comprehensive error handling and user feedback system
* Provides toast notifications, modal dialogs, loading states, and API error handling
*/
class ErrorHandler {
    /**
    * Show a toast notification
    * @param {string} message - The message to display
    * @param {string} type - Type of toast: 'success', 'error', 'warning', 'info'
    */
    static showToast(message, type = 'info') {
    const toastContainer = document.querySelector('.toast-container');
    if (!toastContainer) {
    console.warn('Toast container not found. Creating one.');
    this.createToastContainer();
    }
    const toastId = 'toast-' + Date.now();
    const bgClass = this.getToastBgClass(type);
    const icon = this.getToastIcon(type);
    const toastHtml = `
    <div class="toast ${bgClass} text-white" id="${toastId}" role="alert">
    <div class="d-flex">
    <div class="toast-body">
    ${icon} ${message}
    </div>
    <button type="button" class="btn-close btn-close-white me-2 m-auto" data-bs-dismiss="toast"></button>
    </div>
    </div>
    `;
    toastContainer.insertAdjacentHTML('beforeend', toastHtml);
    const toastElement = document.getElementById(toastId);
    const toast = new bootstrap.Toast(toastElement, { 
    delay: type === 'success' ? 3000 : type === 'error' ? 8000 : 5000 
    });
    toast.show();
    toastElement.addEventListener('hidden.bs.toast', () => {
    toastElement.remove();
    });
    }
    /**
    * Show an error modal dialog
    * @param {string} title - Error title
    * @param {string} message - Error message
    * @param {Object} options - Additional options (buttons, callback, etc.)
    */
    static showError(title, message, options = {}) {
    const modal = this.getOrCreateErrorModal();
    document.getElementById('errorModalTitle').textContent = title;
    document.getElementById('errorModalBody').innerHTML = this.formatErrorMessage(message);
    // Add custom buttons if provided
    if (options.buttons) {
    this.updateModalButtons(options.buttons);
    }
    const errorModal = new bootstrap.Modal(modal);
    errorModal.show();
    // Handle callback if provided
    if (options.onClose) {
    modal.addEventListener('hidden.bs.modal', options.onClose, { once: true });
    }
    }
    /**
    * Show/hide loading overlay
    * @param {boolean} show - Whether to show or hide loading
    * @param {string} message - Loading message
    */
    static showLoading(show, message = 'Processing...') {
    let overlay = document.getElementById('loadingOverlay');
    if (!overlay && show) {
    overlay = this.createLoadingOverlay();
    }
    if (overlay) {
    const messageEl = document.getElementById('loadingMessage');
    if (show) {
    if (messageEl) messageEl.textContent = message;
    overlay.style.display = 'flex';
    document.body.style.overflow = 'hidden'; // Prevent scrolling
    } else {
    overlay.style.display = 'none';
    document.body.style.overflow = ''; // Restore scrolling
    }
    }
    }
    /**
    * Handle API errors with appropriate user messages
    * @param {Error} error - The error object
    * @param {string} context - Context of the operation that failed
    */
    static handleApiError(error, context = 'operation') {
    console.error(`API Error during ${context}:`, error);
    if (error.name === 'TypeError' && error.message.includes('fetch')) {
    this.showError('Connection Error', 
    `Unable to connect to the server during ${context}. Please check your internet connection and try again.`);
    } else if (error.name === 'AbortError') {
    this.showError('Request Timeout', 
    `The ${context} request timed out. Please try again.`);
    } else if (error.message && error.message.includes('NetworkError')) {
    this.showError('Network Error', 
    `A network error occurred during ${context}. Please check your connection and try again.`);
    } else {
    this.showError('Unexpected Error', 
    `An unexpected error occurred during ${context}. Please try again or contact support if the problem persists.`);
    }
    }
    /**
    * Handle API response errors
    * @param {Object} data - Response data from API
    * @param {string} context - Context of the operation
    */
    static handleApiResponseError(data, context = 'operation') {
    if (data.error === 'validation_error') {
    this.showError(data.title || 'Validation Error', data.message);
    // Focus on the first field with an error if field_errors are provided
    if (data.field_errors) {
    const firstErrorField = Object.keys(data.field_errors).find(field => data.field_errors[field]);
    if (firstErrorField) {
    const fieldElement = document.getElementById(firstErrorField) || 
    document.querySelector(`[name="${firstErrorField}"]`);
    if (fieldElement) {
    fieldElement.focus();
    fieldElement.classList.add('is-invalid');
    setTimeout(() => fieldElement.classList.remove('is-invalid'), 3000);
    }
    }
    }
    } else if (data.error === 'ai_config_error') {
    this.showError(data.title || 'AI Configuration Error', data.message);
    // Focus on API key field if available
    const apiKeyField = document.getElementById('apiKey');
    if (apiKeyField) {
    apiKeyField.focus();
    apiKeyField.classList.add('is-invalid');
    setTimeout(() => apiKeyField.classList.remove('is-invalid'), 3000);
    }
    } else if (data.error === 'generation_failed') {
    const message = data.message + (data.fallback_action ? `\n\nSuggestion: ${data.fallback_action}` : '');
    this.showError(data.title || 'Generation Failed', message);
    } else if (data.error === 'server_error') {
    this.showError(data.title || 'Server Error', data.message || 'An unexpected server error occurred.');
    } else {
    this.showError(data.title || 'Error', data.message || `An error occurred during ${context}.`);
    }
    // Handle redirect if provided
    if (data.redirect) {
    setTimeout(() => {
    window.location.href = data.redirect;
    }, 2000);
    }
    }
    /**
    * Validate form fields and show appropriate errors
    * @param {Object} validations - Object with field names as keys and validation functions as values
    * @returns {boolean} - True if all validations pass
    */
    static validateForm(validations) {
    let isValid = true;
    const errors = [];
    for (const [fieldName, validation] of Object.entries(validations)) {
    const field = document.getElementById(fieldName) || document.querySelector(`[name="${fieldName}"]`);
    const result = validation(field);
    if (result !== true) {
    isValid = false;
    errors.push({ field: fieldName, message: result, element: field });
    }
    }
    if (!isValid) {
    // Show first error and focus on field
    const firstError = errors[0];
    this.showError('Validation Error', firstError.message);
    if (firstError.element) {
    firstError.element.focus();
    firstError.element.classList.add('is-invalid');
    setTimeout(() => firstError.element.classList.remove('is-invalid'), 3000);
    }
    }
    return isValid;
    }
    // Helper methods
    static getToastBgClass(type) {
    const classes = {
    'success': 'bg-success',
    'error': 'bg-danger',
    'warning': 'bg-warning',
    'info': 'bg-info'
    };
    return classes[type] || 'bg-info';
    }
    static getToastIcon(type) {
    const icons = {
    'success': '<i class="fas fa-check-circle me-2"></i>',
    'error': '<i class="fas fa-exclamation-circle me-2"></i>',
    'warning': '<i class="fas fa-exclamation-triangle me-2"></i>',
    'info': '<i class="fas fa-info-circle me-2"></i>'
    };
    return icons[type] || icons['info'];
    }
    static formatErrorMessage(message) {
    // Convert newlines to <br> tags for better display
    return message.replace(/\n/g, '<br>');
    }
    static createToastContainer() {
    const container = document.createElement('div');
    container.className = 'toast-container';
    container.style.cssText = 'position: fixed; top: 20px; right: 20px; z-index: 1055;';
    document.body.appendChild(container);
    return container;
    }
    static getOrCreateErrorModal() {
    let modal = document.getElementById('errorModal');
    if (!modal) {
    modal = this.createErrorModal();
    }
    return modal;
    }
    static createErrorModal() {
    const modalHtml = `
    <div class="modal fade" id="errorModal" tabindex="-1">
    <div class="modal-dialog">
    <div class="modal-content">
    <div class="modal-header bg-danger text-white">
    <h5 class="modal-title" id="errorModalTitle">Error</h5>
    <button type="button" class="btn-close btn-close-white" data-bs-dismiss="modal"></button>
    </div>
    <div class="modal-body" id="errorModalBody">
    An error occurred.
    </div>
    <div class="modal-footer" id="errorModalFooter">
    <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">Close</button>
    </div>
    </div>
    </div>
    </div>
    `;
    document.body.insertAdjacentHTML('beforeend', modalHtml);
    return document.getElementById('errorModal');
    }
    static createLoadingOverlay() {
    const overlayHtml = `
    <div class="loading-overlay" id="loadingOverlay" style="position: fixed; top: 0; left: 0; width: 100%; height: 100%; background: rgba(0, 0, 0, 0.5); display: none; justify-content: center; align-items: center; z-index: 1050;">
    <div class="text-center">
    <div class="spinner-border text-light mb-3" role="status" style="width: 3rem; height: 3rem;">
    <span class="visually-hidden">Loading...</span>
    </div>
    <div class="loading-spinner text-white fs-5" id="loadingMessage">Processing...</div>
    </div>
    </div>
    `;
    document.body.insertAdjacentHTML('beforeend', overlayHtml);
    return document.getElementById('loadingOverlay');
    }
    static updateModalButtons(buttons) {
    const footer = document.getElementById('errorModalFooter');
    if (footer && buttons.length > 0) {
    footer.innerHTML = buttons.map(btn => 
    `<button type="button" class="btn ${btn.class || 'btn-secondary'}" ${btn.dismiss ? 'data-bs-dismiss="modal"' : ''} onclick="${btn.onclick || ''}">${btn.text}</button>`
    ).join('');
    }
    }
    }
    
    // Export for use in modules if needed
    if (typeof module !== 'undefined' && module.exports) {
    module.exports = ErrorHandler;
    }
    
    