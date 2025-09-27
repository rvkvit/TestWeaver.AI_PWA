/**
 * Scenario Management JavaScript - Enhanced UI for TestWeaver.AI
 * Provides edit and delete functionality for test scenarios
 */

class ScenarioManager {
    constructor() {
        this.scenarios = [];
        this.editingScenario = null;
        this.selectedScenarios = new Set();
        this.jiraConfig = null;
        this.init();
    }

    init() {
        this.bindEvents();
        this.loadJiraConfig();
        this.loadScenarios();
    }

    bindEvents() {
        // Bulk actions
        document.addEventListener('click', (e) => {
            console.log('Click detected on:', e.target, 'Classes:', e.target.className);
            
            // Handle edit button clicks (including clicks on the icon inside)
            const editBtn = e.target.closest('.edit-scenario-btn');
            if (editBtn) {
                console.log('Edit button clicked for scenario:', editBtn.dataset.scenarioId);
                this.editScenario(editBtn.dataset.scenarioId);
                return;
            }
            
            // Handle delete button clicks (including clicks on the icon inside)
            const deleteBtn = e.target.closest('.delete-scenario-btn');
            if (deleteBtn) {
                this.deleteScenario(deleteBtn.dataset.scenarioId);
                return;
            }
            
            if (e.target.matches('#select-all-scenarios') || e.target.matches('#select-all-btn')) {
                this.selectAllScenarios();
            } else if (e.target.matches('#delete-selected-scenarios')) {
                this.deleteSelectedScenarios();
            } else if (e.target.matches('.scenario-checkbox')) {
                this.toggleScenarioSelection(e.target.dataset.scenarioId);
            } else if (e.target.matches('#save-scenario-btn')) {
                this.saveScenarioEdit();
            } else if (e.target.matches('#cancel-scenario-edit-btn')) {
                this.cancelScenarioEdit();
            } else if (e.target.matches('#jira-config-btn')) {
                this.showJiraConfigModal();
            } else if (e.target.matches('#jira-upload-btn')) {
                this.uploadToJira();
            } else if (e.target.matches('#clear-selection-btn')) {
                this.clearSelection();
            } else if (e.target.matches('#cancel-jira-config')) {
                this.hideJiraConfigModal();
            } else if (e.target.matches('#close-jira-results')) {
                this.hideJiraResultsModal();
            }
        });

        // Form submission for scenario editing
        document.addEventListener('submit', (e) => {
            if (e.target.matches('#edit-scenario-form')) {
                e.preventDefault();
                this.saveScenarioEdit();
            } else if (e.target.matches('#jira-config-form')) {
                e.preventDefault();
                const formData = new FormData(e.target);
                const config = Object.fromEntries(formData.entries());
                this.saveJiraConfig(config);
            }
        });
    }

    async loadScenarios() {
        try {
            console.log('Loading scenarios...');
            const response = await fetch('/session-data');
            const data = await response.json();
            console.log('Session data received:', data);
            if (data.success) {
                this.scenarios = data.scenarios || [];
                console.log('Scenarios loaded:', this.scenarios.length);
                this.renderScenarios();
                this.updateTestingCultureIndicator(data.testing_culture || 'traditional');
            } else {
                console.error('Failed to load session data:', data);
                this.showNotification('Failed to load scenarios', 'error');
            }
        } catch (error) {
            console.error('Error loading scenarios:', error);
            this.showNotification('Error loading scenarios', 'error');
        }
    }

    renderScenarios() {
        const container = document.getElementById('scenarios-container');
        if (!container) return;

        if (this.scenarios.length === 0) {
            container.innerHTML = `
                <div class="text-center py-8">
                    <div class="text-gray-500 mb-4">
                        <i class="fas fa-clipboard-list text-4xl"></i>
                    </div>
                    <p class="text-gray-600">No scenarios generated yet.</p>
                    <p class="text-sm text-gray-500">Generate scenarios from the dashboard to get started.</p>
                </div>
            `;
            return;
        }

        const scenariosHtml = this.scenarios.map(scenario => this.renderScenarioCard(scenario)).join('');
        
        container.innerHTML = '<div class="space-y-4">' + scenariosHtml + '</div>';
        this.updateSelectionUI();
    }

    renderScenarioCard(scenario) {
        const priorityColors = {
            'High': 'bg-red-100 text-red-800',
            'Medium': 'bg-yellow-100 text-yellow-800',
            'Low': 'bg-green-100 text-green-800'
        };

        const stepsHtml = scenario.steps.map(step => `<li class="text-sm text-gray-600">${step}</li>`).join('');

        return `
            <div class="bg-white border border-gray-200 rounded-lg p-6 shadow-sm hover:shadow-md transition-shadow">
                <div class="flex items-start justify-between mb-4">
                    <div class="flex items-center space-x-3">
                        <input type="checkbox" class="scenario-checkbox rounded border-gray-300 text-blue-600 focus:ring-blue-500" 
                               data-scenario-id="${scenario.id}" ${this.selectedScenarios.has(scenario.id) ? 'checked' : ''}>
                        <div>
                            <h3 class="text-lg font-semibold text-gray-900">${scenario.title}</h3>
                            <div class="flex items-center space-x-2 mt-1">
                                <span class="px-2 py-1 text-xs font-medium ${priorityColors[scenario.priority] || 'bg-gray-100 text-gray-800'} rounded-full">
                                    ${scenario.priority}
                                </span>
                                <span class="px-2 py-1 text-xs font-medium bg-blue-100 text-blue-800 rounded-full">
                                    ${scenario.test_type}
                                </span>
                            </div>
                        </div>
                    </div>
                    <div class="flex items-center space-x-2">
                        <button class="edit-scenario-btn p-2 text-gray-400 hover:text-blue-600 transition-colors" 
                                data-scenario-id="${scenario.id}" title="Edit scenario">
                            <i class="fas fa-edit"></i>
                        </button>
                        <button class="delete-scenario-btn p-2 text-gray-400 hover:text-red-600 transition-colors" 
                                data-scenario-id="${scenario.id}" title="Delete scenario">
                            <i class="fas fa-trash"></i>
                        </button>
                    </div>
                </div>
                
                <div class="mb-4">
                    <p class="text-gray-700">${scenario.description}</p>
                </div>
                
                <div class="grid md:grid-cols-2 gap-4 mb-4">
                    <div>
                        <h4 class="font-medium text-gray-900 mb-2">Preconditions</h4>
                        <p class="text-sm text-gray-600">${scenario.preconditions}</p>
                    </div>
                    <div>
                        <h4 class="font-medium text-gray-900 mb-2">Expected Result</h4>
                        <p class="text-sm text-gray-600">${scenario.expected_result}</p>
                    </div>
                </div>
                
                <div>
                    <h4 class="font-medium text-gray-900 mb-2">Test Steps</h4>
                    <ol class="list-decimal list-inside space-y-1">
                        ${stepsHtml}
                    </ol>
                </div>
                
                <div class="mt-4 pt-4 border-t border-gray-200">
                    <p class="text-xs text-gray-500">Created: ${new Date(scenario.created_at).toLocaleString()}</p>
                </div>
            </div>
        `;
    }

    toggleSelectAll() {
        const selectAllCheckbox = document.getElementById('select-all-scenarios');
        const checkboxes = document.querySelectorAll('.scenario-checkbox');
        
        if (selectAllCheckbox.checked) {
            checkboxes.forEach(checkbox => {
                checkbox.checked = true;
                this.selectedScenarios.add(checkbox.dataset.scenarioId);
            });
        } else {
            checkboxes.forEach(checkbox => {
                checkbox.checked = false;
                this.selectedScenarios.delete(checkbox.dataset.scenarioId);
            });
        }
        
        this.updateSelectionUI();
    }

    toggleScenarioSelection(checkbox) {
        const scenarioId = checkbox.dataset.scenarioId;
        
        if (checkbox.checked) {
            this.selectedScenarios.add(scenarioId);
        } else {
            this.selectedScenarios.delete(scenarioId);
        }
        
        this.updateSelectionUI();
    }

    updateSelectionUI() {
        const selectedCount = this.selectedScenarios.size;
        const totalCount = this.scenarios.length;
        
        // Update selection count
        const countElement = document.getElementById('selection-count');
        if (countElement) {
            countElement.textContent = `${selectedCount} selected`;
        }
        
        // Update select all checkbox
        const selectAllCheckbox = document.getElementById('select-all-scenarios');
        if (selectAllCheckbox) {
            selectAllCheckbox.checked = selectedCount === totalCount && totalCount > 0;
            selectAllCheckbox.indeterminate = selectedCount > 0 && selectedCount < totalCount;
        }
        
        // Update delete button
        const deleteButton = document.getElementById('delete-selected-scenarios');
        if (deleteButton) {
            deleteButton.disabled = selectedCount === 0;
        }
    }

    async deleteSelectedScenarios() {
        if (this.selectedScenarios.size === 0) return;
        
        const confirmed = await this.showConfirmDialog(
            'Delete Selected Scenarios',
            `Are you sure you want to delete ${this.selectedScenarios.size} selected scenario(s)? This action cannot be undone.`
        );
        
        if (!confirmed) return;
        
        try {
            const response = await fetch('/delete-scenarios', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    scenario_ids: Array.from(this.selectedScenarios)
                })
            });
            
            const data = await response.json();
            
            if (data.success) {
                this.scenarios = data.scenarios;
                this.selectedScenarios.clear();
                this.renderScenarios();
                this.showNotification(data.message, 'success');
            } else {
                this.showNotification(data.message || 'Failed to delete scenarios', 'error');
            }
        } catch (error) {
            console.error('Error deleting scenarios:', error);
            this.showNotification('Error deleting scenarios', 'error');
        }
    }

    async deleteScenario(scenarioId) {
        const scenario = this.scenarios.find(s => s.id === scenarioId);
        if (!scenario) return;
        
        const confirmed = await this.showConfirmDialog(
            'Delete Scenario',
            `Are you sure you want to delete "${scenario.title}"? This action cannot be undone.`
        );
        
        if (!confirmed) return;
        
        try {
            const response = await fetch('/delete-scenarios', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    scenario_ids: [scenarioId]
                })
            });
            
            const data = await response.json();
            
            if (data.success) {
                this.scenarios = data.scenarios;
                this.selectedScenarios.delete(scenarioId);
                this.renderScenarios();
                this.showNotification(data.message, 'success');
            } else {
                this.showNotification(data.message || 'Failed to delete scenario', 'error');
            }
        } catch (error) {
            console.error('Error deleting scenario:', error);
            this.showNotification('Error deleting scenario', 'error');
        }
    }

    editScenario(scenarioId) {
        console.log('editScenario called with ID:', scenarioId);
        console.log('Available scenarios:', this.scenarios);
        const scenario = this.scenarios.find(s => s.id === scenarioId);
        console.log('Found scenario:', scenario);
        if (!scenario) {
            console.error('Scenario not found with ID:', scenarioId);
            return;
        }
        
        this.editingScenario = { ...scenario };
        this.showEditModal(scenario);
    }

    showEditModal(scenario) {
        console.log('showEditModal called with scenario:', scenario);
        const modal = document.getElementById('edit-scenario-modal');
        console.log('Modal element found:', modal);
        if (!modal) {
            console.log('Modal not found, creating it...');
            this.createEditModal();
            return this.showEditModal(scenario);
        }
        
        // Populate form
        console.log('Populating form fields...');
        document.getElementById('edit-scenario-title').value = scenario.title;
        document.getElementById('edit-scenario-description').value = scenario.description;
        document.getElementById('edit-scenario-priority').value = scenario.priority;
        document.getElementById('edit-scenario-test-type').value = scenario.test_type || 'Functional';
        document.getElementById('edit-scenario-preconditions').value = scenario.preconditions;
        document.getElementById('edit-scenario-expected-result').value = scenario.expected_result;
        document.getElementById('edit-scenario-steps').value = scenario.steps.join('\n');
        
        console.log('Showing modal...');
        modal.classList.remove('hidden');
        document.body.classList.add('overflow-hidden');
    }

    createEditModal() {
        console.log('Creating edit modal for scenarios...');
        const modalHtml = `
            <div id="edit-scenario-modal" class="fixed inset-0 bg-black bg-opacity-50 z-50 hidden">
                <div class="flex items-center justify-center min-h-screen p-4">
                    <div class="bg-white rounded-lg max-w-2xl w-full max-h-screen overflow-y-auto">
                        <div class="p-6">
                            <div class="flex items-center justify-between mb-4">
                                <h2 class="text-xl font-semibold text-gray-900">Edit Scenario</h2>
                                <button id="cancel-scenario-edit-btn" class="text-gray-400 hover:text-gray-600">
                                    <i class="fas fa-times"></i>
                                </button>
                            </div>
                            
                            <form id="edit-scenario-form" class="space-y-4">
                                <div>
                                    <label class="block text-sm font-medium text-gray-700 mb-1">Title</label>
                                    <input type="text" id="edit-scenario-title" class="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-blue-500 focus:border-blue-500" required>
                                </div>
                                
                                <div>
                                    <label class="block text-sm font-medium text-gray-700 mb-1">Description</label>
                                    <textarea id="edit-scenario-description" rows="3" class="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-blue-500 focus:border-blue-500" required></textarea>
                                </div>
                                
                                <div class="grid grid-cols-2 gap-4">
                                    <div>
                                        <label class="block text-sm font-medium text-gray-700 mb-1">Priority</label>
                                        <select id="edit-scenario-priority" class="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-blue-500 focus:border-blue-500">
                                            <option value="High">High</option>
                                            <option value="Medium">Medium</option>
                                            <option value="Low">Low</option>
                                            <option value="Critical">Critical</option>
                                        </select>
                                    </div>
                                    <div>
                                        <label class="block text-sm font-medium text-gray-700 mb-1">Test Type</label>
                                        <select id="edit-scenario-test-type" class="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-blue-500 focus:border-blue-500">
                                            <option value="Functional">Functional</option>
                                            <option value="Integration">Integration</option>
                                            <option value="Unit">Unit</option>
                                            <option value="End-to-End">End-to-End</option>
                                            <option value="Performance">Performance</option>
                                            <option value="Security">Security</option>
                                            <option value="Usability">Usability</option>
                                            <option value="Regression">Regression</option>
                                            <option value="Smoke">Smoke</option>
                                            <option value="API">API</option>
                                        </select>
                                    </div>
                                </div>
                                
                                <div>
                                    <label class="block text-sm font-medium text-gray-700 mb-1">Preconditions</label>
                                    <textarea id="edit-scenario-preconditions" rows="2" class="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-blue-500 focus:border-blue-500" required></textarea>
                                </div>
                                
                                <div>
                                    <label class="block text-sm font-medium text-gray-700 mb-1">Expected Result</label>
                                    <textarea id="edit-scenario-expected-result" rows="2" class="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-blue-500 focus:border-blue-500" required></textarea>
                                </div>
                                
                                <div>
                                    <label class="block text-sm font-medium text-gray-700 mb-1">Test Steps (one per line)</label>
                                    <textarea id="edit-scenario-steps" rows="4" class="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-blue-500 focus:border-blue-500" required></textarea>
                                </div>
                                
                                <div class="flex justify-end space-x-3 pt-4">
                                    <button type="button" id="cancel-scenario-edit-btn" class="px-4 py-2 text-gray-700 bg-gray-200 rounded-lg hover:bg-gray-300">
                                        Cancel
                                    </button>
                                    <button type="submit" id="save-scenario-btn" class="px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700">
                                        Save Changes
                                    </button>
                                </div>
                            </form>
                        </div>
                    </div>
                </div>
            </div>
        `;
        
        document.body.insertAdjacentHTML('beforeend', modalHtml);
    }

    async saveScenarioEdit() {
        if (!this.editingScenario) return;
        
        const formData = {
            title: document.getElementById('edit-scenario-title').value.trim(),
            description: document.getElementById('edit-scenario-description').value.trim(),
            priority: document.getElementById('edit-scenario-priority').value,
            test_type: document.getElementById('edit-scenario-test-type').value,
            preconditions: document.getElementById('edit-scenario-preconditions').value.trim(),
            expected_result: document.getElementById('edit-scenario-expected-result').value.trim(),
            steps: document.getElementById('edit-scenario-steps').value.trim().split('\n').filter(step => step.trim())
        };
        
        // Validate form
        if (!formData.title || !formData.description || !formData.preconditions || !formData.expected_result || formData.steps.length === 0) {
            this.showNotification('Please fill in all required fields', 'error');
            return;
        }
        
        // Update the scenario
        const updatedScenario = {
            ...this.editingScenario,
            ...formData
        };
        
        // Update in scenarios array
        const index = this.scenarios.findIndex(s => s.id === this.editingScenario.id);
        if (index !== -1) {
            this.scenarios[index] = updatedScenario;
        }
        
        try {
            const response = await fetch('/update-scenarios', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    scenarios: this.scenarios
                })
            });
            
            const data = await response.json();
            
            if (data.success) {
                this.hideEditModal();
                this.renderScenarios();
                this.showNotification(data.message, 'success');
            } else {
                this.showNotification(data.message || 'Failed to update scenario', 'error');
            }
        } catch (error) {
            console.error('Error updating scenario:', error);
            this.showNotification('Error updating scenario', 'error');
        }
    }

    cancelScenarioEdit() {
        this.hideEditModal();
    }

    hideEditModal() {
        const modal = document.getElementById('edit-scenario-modal');
        if (modal) {
            modal.classList.add('hidden');
            document.body.classList.remove('overflow-hidden');
        }
        this.editingScenario = null;
    }

    showConfirmDialog(title, message) {
        return new Promise((resolve) => {
            const confirmed = confirm(`${title}\n\n${message}`);
            resolve(confirmed);
        });
    }

    updateTestingCultureIndicator(testingCulture) {
        const indicator = document.getElementById('testing-culture-indicator');
        if (!indicator) return;
        
        if (testingCulture === 'bdd') {
            indicator.className = 'flex items-center px-3 py-1 rounded-full text-xs font-medium bg-green-100 text-green-800';
            indicator.innerHTML = '<i class="fas fa-users mr-1"></i>BDD Format';
        } else {
            indicator.className = 'flex items-center px-3 py-1 rounded-full text-xs font-medium bg-blue-100 text-blue-800';
            indicator.innerHTML = '<i class="fas fa-check-circle mr-1"></i>Traditional Format';
        }
    }

    showNotification(message, type = 'info') {
        // Create or update notification
        let notification = document.getElementById('notification');
        if (!notification) {
            notification = document.createElement('div');
            notification.id = 'notification';
            notification.className = 'fixed top-4 right-4 z-50 px-4 py-3 rounded-lg shadow-lg max-w-sm';
            document.body.appendChild(notification);
        }
        
        const colors = {
            success: 'bg-green-500 text-white',
            error: 'bg-red-500 text-white',
            info: 'bg-blue-500 text-white'
        };
        
        notification.className = `fixed top-4 right-4 z-50 px-4 py-3 rounded-lg shadow-lg max-w-sm ${colors[type] || colors.info}`;
        notification.textContent = message;
        
        // Auto-hide after 5 seconds
        setTimeout(() => {
            if (notification.parentNode) {
                notification.parentNode.removeChild(notification);
            }
        }, 5000);
    }

    // Jira Integration Methods
    async loadJiraConfig() {
        try {
            const response = await fetch('/jira-config');
            const data = await response.json();
            if (data.success) {
                this.jiraConfig = data.config;
                this.updateJiraUI();
            }
        } catch (error) {
            console.error('Error loading Jira config:', error);
        }
    }

    updateJiraUI() {
        const jiraConfigBtn = document.getElementById('jira-config-btn');
        const jiraUploadBtn = document.getElementById('jira-upload-btn');
        
        if (this.jiraConfig && this.jiraConfig.configured) {
            if (jiraConfigBtn) {
                jiraConfigBtn.innerHTML = '<i class="fas fa-check-circle me-2"></i>Jira Connected';
                jiraConfigBtn.className = 'btn btn-success';
            }
            if (jiraUploadBtn) {
                jiraUploadBtn.disabled = false;
            }
        } else {
            if (jiraConfigBtn) {
                jiraConfigBtn.innerHTML = '<i class="fas fa-cog me-2"></i>Configure Jira';
                jiraConfigBtn.className = 'btn btn-outline-info';
            }
            if (jiraUploadBtn) {
                jiraUploadBtn.disabled = true;
            }
        }
    }

    updateSelectionUI() {
        const selectedCount = this.selectedScenarios.size;
        const bulkActions = document.getElementById('bulk-actions');
        const selectedCountSpan = document.getElementById('selected-count');
        const selectAllBtn = document.getElementById('select-all-btn');
        const selectionInfo = document.getElementById('selection-info');
        
        if (selectedCount > 0) {
            bulkActions?.classList.remove('d-none');
            if (selectedCountSpan) selectedCountSpan.textContent = selectedCount;
            if (selectAllBtn) {
                selectAllBtn.innerHTML = '<i class="fas fa-minus-square"></i>Deselect All';
                selectAllBtn.className = 'btn-modern btn-warning-modern';
            }
            if (selectionInfo) {
                selectionInfo.textContent = `${selectedCount} scenario${selectedCount > 1 ? 's' : ''} selected`;
                selectionInfo.className = 'selection-info selected';
            }
        } else {
            bulkActions?.classList.add('d-none');
            if (selectedCountSpan) selectedCountSpan.textContent = '0'; // Fix: Always show 0 when no items selected
            if (selectAllBtn) {
                selectAllBtn.innerHTML = '<i class="fas fa-check-square"></i>Select All';
                selectAllBtn.className = 'btn-modern btn-outline-modern';
            }
            if (selectionInfo) {
                selectionInfo.textContent = 'No items selected';
                selectionInfo.className = 'selection-info';
            }
        }
    }

    toggleScenarioSelection(scenarioId) {
        if (this.selectedScenarios.has(scenarioId)) {
            this.selectedScenarios.delete(scenarioId);
        } else {
            this.selectedScenarios.add(scenarioId);
        }
        this.updateSelectionUI();
        this.updateScenarioCheckboxes();
    }

    selectAllScenarios() {
        if (this.selectedScenarios.size === this.scenarios.length) {
            // Deselect all
            this.selectedScenarios.clear();
        } else {
            // Select all
            this.scenarios.forEach(scenario => {
                this.selectedScenarios.add(scenario.id);
            });
        }
        this.updateSelectionUI();
        this.updateScenarioCheckboxes();
    }

    updateScenarioCheckboxes() {
        this.scenarios.forEach(scenario => {
            const checkbox = document.querySelector(`input[data-scenario-id="${scenario.id}"]`);
            if (checkbox) {
                checkbox.checked = this.selectedScenarios.has(scenario.id);
            }
        });
    }

    async uploadToJira() {
        if (this.selectedScenarios.size === 0) {
            this.showNotification('Please select scenarios to upload', 'error');
            return;
        }

        if (!this.jiraConfig || !this.jiraConfig.configured) {
            this.showNotification('Please configure Jira settings first', 'error');
            return;
        }

        try {
            const response = await fetch('/jira-upload', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({
                    items: Array.from(this.selectedScenarios),
                    item_type: 'scenarios'
                })
            });

            const data = await response.json();
            if (data.success) {
                this.showJiraResults(data);
                this.selectedScenarios.clear();
                this.updateSelectionUI();
                this.updateScenarioCheckboxes();
            } else {
                this.showNotification(`Upload failed: ${data.message}`, 'error');
            }
        } catch (error) {
            console.error('Error uploading to Jira:', error);
            this.showNotification('Error uploading to Jira', 'error');
        }
    }

    showJiraResults(data) {
        const modal = document.getElementById('jira-results-modal');
        const content = document.getElementById('jira-results-content');
        
        const successful = data.results.filter(r => r.success);
        const failed = data.results.filter(r => !r.success);
        
        let html = `
            <div class="mb-4">
                <h4 class="text-lg font-semibold">Upload Summary</h4>
                <p class="text-sm text-gray-600">
                    Total: ${data.summary.total} | 
                    Successful: <span class="text-green-600">${data.summary.successful}</span> | 
                    Failed: <span class="text-red-600">${data.summary.failed}</span>
                </p>
            </div>
        `;
        
        if (successful.length > 0) {
            html += `
                <div class="mb-4">
                    <h5 class="font-medium text-green-600">Successfully Created Issues:</h5>
                    <ul class="mt-2 space-y-1">
                        ${successful.map(result => `
                            <li class="text-sm">
                                <a href="${result.jira_url}" target="_blank" class="text-blue-600 hover:text-blue-500">
                                    ${result.jira_key}
                                </a>
                                - ${result.title}
                            </li>
                        `).join('')}
                    </ul>
                </div>
            `;
        }
        
        if (failed.length > 0) {
            html += `
                <div>
                    <h5 class="font-medium text-red-600">Failed to Create:</h5>
                    <ul class="mt-2 space-y-1">
                        ${failed.map(result => `
                            <li class="text-sm text-red-600">
                                ${result.title} - ${result.error}
                            </li>
                        `).join('')}
                    </ul>
                </div>
            `;
        }
        
        content.innerHTML = html;
        modal.classList.remove('hidden');
    }

    // Additional UI Methods
    clearSelection() {
        this.selectedScenarios.clear();
        this.updateSelectionUI();
        this.updateScenarioCheckboxes();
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
    }

    hideJiraResultsModal() {
        const modal = document.getElementById('jira-results-modal');
        modal.classList.add('hidden');
    }

    async saveJiraConfig(formData) {
        try {
            const response = await fetch('/jira-config', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify(formData)
            });

            const data = await response.json();
            if (data.success) {
                this.jiraConfig = { ...formData, configured: true };
                this.updateJiraUI();
                this.hideJiraConfigModal();
                this.showNotification('Jira configuration saved successfully', 'success');
            } else {
                this.showNotification(`Configuration failed: ${data.message}`, 'error');
            }
        } catch (error) {
            console.error('Error saving Jira config:', error);
            this.showNotification('Error saving Jira configuration', 'error');
        }
    }
}

// Initialize when DOM is loaded
document.addEventListener('DOMContentLoaded', () => {
    if (document.getElementById('scenarios-container')) {
        new ScenarioManager();
    }
});
