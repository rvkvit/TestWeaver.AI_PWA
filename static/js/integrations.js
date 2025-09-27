class IntegrationsManager {
    constructor() {
        this.jiraConfig = null;
        this.init();
    }

    init() {
        this.bindEvents();
        this.loadIntegrationStatus();
        this.loadStats();
    }

    bindEvents() {
        document.addEventListener('click', (e) => {
            if (e.target.matches('#configure-jira-btn')) {
                this.showJiraConfigModal();
            } else if (e.target.matches('#cancel-jira-config')) {
                this.hideJiraConfigModal();
            } else if (e.target.matches('#test-jira-connection')) {
                this.testJiraConnection();
            }
        });

        document.addEventListener('submit', (e) => {
            if (e.target.matches('#jira-config-form')) {
                e.preventDefault();
                const formData = new FormData(e.target);
                const config = Object.fromEntries(formData.entries());
                this.saveJiraConfig(config);
            }
        });
    }

    async loadIntegrationStatus() {
        try {
            const response = await fetch('/jira-config');
            const data = await response.json();
            if (data.success && data.config && data.config.configured) {
                this.jiraConfig = data.config;
                this.updateJiraStatus(true);
            } else {
                this.updateJiraStatus(false);
            }
        } catch (error) {
            console.error('Error loading integration status:', error);
            this.updateJiraStatus(false);
        }
    }

    updateJiraStatus(connected) {
        const jiraCard = document.getElementById('jira-card');
        const jiraStatus = document.getElementById('jira-status');
        const configureBtn = document.getElementById('configure-jira-btn');
        const activeIntegrations = document.getElementById('active-integrations');

        if (connected) {
            jiraCard.classList.add('connected');
            jiraStatus.innerHTML = '<i class="fas fa-check-circle mr-1"></i>Connected';
            jiraStatus.className = 'status-badge status-connected';
            configureBtn.innerHTML = '<i class="fas fa-edit mr-2"></i>Update Configuration';
            activeIntegrations.textContent = '1';
        } else {
            jiraCard.classList.remove('connected');
            jiraStatus.innerHTML = '<i class="fas fa-times-circle mr-1"></i>Disconnected';
            jiraStatus.className = 'status-badge status-disconnected';
            configureBtn.innerHTML = '<i class="fas fa-cog mr-2"></i>Configure Jira Integration';
            activeIntegrations.textContent = '0';
        }
    }

    async loadStats() {
        try {
            const response = await fetch('/integration-stats');
            if (response.ok) {
                const stats = await response.json();
                document.getElementById('total-uploads').textContent = stats.total || 0;
                document.getElementById('successful-uploads').textContent = stats.successful || 0;
                document.getElementById('failed-uploads').textContent = stats.failed || 0;
            }
        } catch (error) {
            console.error('Error loading stats:', error);
        }
    }

    showJiraConfigModal() {
        const modal = document.getElementById('jira-config-modal');
        if (this.jiraConfig) {
            // Pre-fill form with existing config
            document.getElementById('jira-url').value = this.jiraConfig.base_url || '';
            document.getElementById('jira-username').value = this.jiraConfig.username || '';
            document.getElementById('jira-project').value = this.jiraConfig.project_key || '';
            document.getElementById('jira-issue-type').value = this.jiraConfig.issue_type || 'Task';
        }
        modal.classList.remove('hidden');
    }

    hideJiraConfigModal() {
        const modal = document.getElementById('jira-config-modal');
        modal.classList.add('hidden');
        // Clear form
        document.getElementById('jira-config-form').reset();
    }

    async testJiraConnection() {
        const formData = new FormData(document.getElementById('jira-config-form'));
        const config = Object.fromEntries(formData.entries());
        
        const testBtn = document.getElementById('test-jira-connection');
        const originalText = testBtn.innerHTML;
        
        try {
            testBtn.innerHTML = '<i class="fas fa-spinner fa-spin mr-2"></i>Testing...';
            testBtn.disabled = true;
            
            const response = await fetch('/test-jira-connection', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify(config)
            });
            
            const result = await response.json();
            
            if (result.success) {
                this.showNotification('Connection successful!', 'success');
                testBtn.innerHTML = '<i class="fas fa-check mr-2"></i>Connected';
                testBtn.className = 'btn-modern btn-success-modern';
                setTimeout(() => {
                    testBtn.innerHTML = originalText;
                    testBtn.className = 'btn-modern btn-outline-modern';
                    testBtn.disabled = false;
                }, 2000);
            } else {
                this.showNotification(`Connection failed: ${result.message}`, 'error');
                testBtn.innerHTML = '<i class="fas fa-times mr-2"></i>Failed';
                testBtn.className = 'btn-modern btn-outline-modern';
                setTimeout(() => {
                    testBtn.innerHTML = originalText;
                    testBtn.disabled = false;
                }, 2000);
            }
        } catch (error) {
            console.error('Error testing connection:', error);
            this.showNotification('Error testing connection', 'error');
            testBtn.innerHTML = originalText;
            testBtn.disabled = false;
        }
    }

    async saveJiraConfig(config) {
        const submitBtn = document.querySelector('#jira-config-form button[type="submit"]');
        const submitText = document.getElementById('jira-config-submit-text');
        const loadingIcon = document.getElementById('jira-config-loading');
        
        try {
            submitText.classList.add('hidden');
            loadingIcon.classList.remove('hidden');
            submitBtn.disabled = true;
            
            const response = await fetch('/jira-config', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify(config)
            });
            
            const result = await response.json();
            
            if (result.success) {
                this.jiraConfig = { ...config, configured: true };
                this.updateJiraStatus(true);
                this.hideJiraConfigModal();
                this.showNotification('Jira configuration saved successfully!', 'success');
            } else {
                this.showNotification(`Configuration failed: ${result.message}`, 'error');
            }
        } catch (error) {
            console.error('Error saving configuration:', error);
            this.showNotification('Error saving configuration', 'error');
        } finally {
            submitText.classList.remove('hidden');
            loadingIcon.classList.add('hidden');
            submitBtn.disabled = false;
        }
    }

    showNotification(message, type) {
        const notification = document.createElement('div');
        const colors = {
            success: 'bg-green-500 text-white',
            error: 'bg-red-500 text-white',
            info: 'bg-blue-500 text-white'
        };
        
        notification.className = `fixed top-4 right-4 z-50 px-6 py-4 rounded-lg shadow-lg max-w-sm ${colors[type] || colors.info}`;
        notification.textContent = message;
        
        document.body.appendChild(notification);
        
        // Auto-hide after 5 seconds
        setTimeout(() => {
            if (notification.parentNode) {
                notification.parentNode.removeChild(notification);
            }
        }, 5000);
    }
}

// Initialize when DOM is loaded
document.addEventListener('DOMContentLoaded', () => {
    new IntegrationsManager();
});
