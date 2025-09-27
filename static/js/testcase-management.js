/**
 * Test Case Management JavaScript - Enhanced UI for TestWeaver.AI
 */

class TestCaseManager {
    constructor() {
        this.testCases = [];
        this.editingTestCase = null;
        this.selectedTestCases = new Set();
        this.jiraConfig = null;
        this.init();
    }

    init() {
        this.bindEvents();
        this.loadJiraConfig();
        this.loadTestCases();
    }

    bindEvents() {
        // Bulk actions
        document.addEventListener('click', (e) => {
            console.log('Click detected on:', e.target, 'Classes:', e.target.className);
            
            // Handle edit button clicks (including clicks on the icon inside)
            const editBtn = e.target.closest('.edit-testcase-btn');
            if (editBtn) {
                console.log('Edit button clicked for test case:', editBtn.dataset.testcaseId);
                this.editTestCase(editBtn.dataset.testcaseId);
                return;
            }
            
            // Handle delete button clicks (including clicks on the icon inside)
            const deleteBtn = e.target.closest('.delete-testcase-btn');
            if (deleteBtn) {
                this.deleteTestCase(deleteBtn.dataset.testcaseId);
                return;
            }
            
            // Handle remove test step button clicks
            const removeStepBtn = e.target.closest('.remove-test-step-btn');
            if (removeStepBtn) {
                this.removeTestStep(removeStepBtn);
                return;
            }
            
            if (e.target.matches('#select-all-testcases') || e.target.matches('#select-all-btn')) {
                this.selectAllTestCases();
            } else if (e.target.matches('#delete-selected-testcases')) {
                this.deleteSelectedTestCases();
            } else if (e.target.matches('.testcase-checkbox')) {
                this.toggleTestCaseSelection(e.target.dataset.testcaseId);
            } else if (e.target.matches('#save-testcase-btn')) {
                this.saveTestCaseEdit();
            } else if (e.target.matches('#cancel-testcase-edit-btn') || e.target.matches('#close-testcase-modal-btn')) {
                this.cancelTestCaseEdit();
            } else if (e.target.matches('#add-test-step-btn')) {
                this.addTestStep();
            } else if (e.target.matches('#debug-test-steps-btn')) {
                this.debugTestSteps();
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

        // Form submission for test case editing
        document.addEventListener('submit', (e) => {
            if (e.target.matches('#edit-testcase-form')) {
                e.preventDefault();
                this.saveTestCaseEdit();
            } else if (e.target.matches('#jira-config-form')) {
                e.preventDefault();
                const formData = new FormData(e.target);
                const config = Object.fromEntries(formData.entries());
                this.saveJiraConfig(config);
            }
        });
    }

    async loadTestCases() {
        try {
            console.log('Loading test cases...');
            const response = await fetch('/session-data');
            const data = await response.json();
            console.log('Session data received:', data);
            if (data.success) {
                this.testCases = data.test_cases || [];
                console.log('Test cases loaded:', this.testCases.length);
                this.renderTestCases();
                this.updateTestingCultureIndicator(data.testing_culture || 'traditional');
            } else {
                console.error('Failed to load session data:', data);
                this.showNotification('Failed to load test cases', 'error');
            }
        } catch (error) {
            console.error('Error loading test cases:', error);
            this.showNotification('Error loading test cases', 'error');
        }
    }

    renderTestCases() {
        const container = document.getElementById('testcases-container');
        if (!container) return;

        if (this.testCases.length === 0) {
            container.innerHTML = `
                <div class="text-center py-8">
                    <div class="text-gray-500 mb-4">
                        <i class="fas fa-tasks text-4xl"></i>
                    </div>
                    <p class="text-gray-600">No test cases generated yet.</p>
                    <p class="text-sm text-gray-500">Generate scenarios first, then create test cases from them.</p>
                </div>
            `;
            return;
        }

        const testCasesHtml = this.testCases.map(testCase => this.renderTestCaseCard(testCase)).join('');
        
        container.innerHTML = '<div class="space-y-4">' + testCasesHtml + '</div>';
        this.updateSelectionUI();
    }

    renderTestCaseCard(testCase) {
        const priorityColors = {
            'High': 'bg-red-100 text-red-800',
            'Medium': 'bg-yellow-100 text-yellow-800',
            'Low': 'bg-green-100 text-green-800'
        };

        const stepsHtml = testCase.test_steps.map((step, index) => `
            <div class="flex items-start space-x-3 p-3 bg-gray-50 rounded-lg">
                <span class="flex-shrink-0 w-6 h-6 bg-blue-100 text-blue-800 rounded-full flex items-center justify-center text-xs font-medium">
                    ${step.step_no || index + 1}
                </span>
                <div class="flex-1 min-w-0">
                    <p class="text-sm font-medium text-gray-900">${step.action}</p>
                    <p class="text-xs text-gray-600 mt-1"><strong>Expected:</strong> ${step.expected}</p>
                </div>
            </div>
        `).join('');

        return `
            <div class="bg-white border border-gray-200 rounded-lg p-6 shadow-sm hover:shadow-md transition-shadow">
                <div class="flex items-start justify-between mb-4">
                    <div class="flex items-center space-x-3">
                        <input type="checkbox" class="testcase-checkbox rounded border-gray-300 text-blue-600 focus:ring-blue-500" 
                               data-testcase-id="${testCase.id}" ${this.selectedTestCases.has(testCase.id) ? 'checked' : ''}>
                        <div>
                            <h3 class="text-lg font-semibold text-gray-900">${testCase.title}</h3>
                            <div class="flex items-center space-x-2 mt-1">
                                <span class="px-2 py-1 text-xs font-medium ${priorityColors[testCase.priority] || 'bg-gray-100 text-gray-800'} rounded-full">
                                    ${testCase.priority}
                                </span>
                                <span class="px-2 py-1 text-xs font-medium bg-blue-100 text-blue-800 rounded-full">
                                    ${testCase.test_type}
                                </span>
                            </div>
                        </div>
                    </div>
                    <div class="flex items-center space-x-2">
                        <button class="edit-testcase-btn p-2 text-gray-400 hover:text-blue-600 transition-colors" 
                                data-testcase-id="${testCase.id}" title="Edit test case">
                            <i class="fas fa-edit"></i>
                        </button>
                        <button class="delete-testcase-btn p-2 text-gray-400 hover:text-red-600 transition-colors" 
                                data-testcase-id="${testCase.id}" title="Delete test case">
                            <i class="fas fa-trash"></i>
                        </button>
                    </div>
                </div>
                
                <div class="mb-4">
                    <p class="text-gray-700">${testCase.description}</p>
                </div>
                
                <div class="grid md:grid-cols-2 gap-4 mb-4">
                    <div>
                        <h4 class="font-medium text-gray-900 mb-2">Preconditions</h4>
                        <p class="text-sm text-gray-600">${testCase.preconditions}</p>
                    </div>
                    <div>
                        <h4 class="font-medium text-gray-900 mb-2">Test Data</h4>
                        <p class="text-sm text-gray-600">${testCase.test_data}</p>
                    </div>
                </div>
                
                <div class="mb-4">
                    <h4 class="font-medium text-gray-900 mb-3">Test Steps</h4>
                    <div class="space-y-2">
                        ${stepsHtml}
                    </div>
                </div>
                
                <div class="mb-4">
                    <h4 class="font-medium text-gray-900 mb-2">Expected Result</h4>
                    <p class="text-sm text-gray-600">${testCase.expected_result}</p>
                </div>
                
                <div class="pt-4 border-t border-gray-200">
                    <p class="text-xs text-gray-500">Created: ${new Date(testCase.created_at).toLocaleString()}</p>
                </div>
            </div>
        `;
    }

    toggleSelectAll() {
        const selectAllCheckbox = document.getElementById('select-all-testcases');
        const checkboxes = document.querySelectorAll('.testcase-checkbox');
        
        if (selectAllCheckbox.checked) {
            checkboxes.forEach(checkbox => {
                checkbox.checked = true;
                this.selectedTestCases.add(checkbox.dataset.testcaseId);
            });
        } else {
            checkboxes.forEach(checkbox => {
                checkbox.checked = false;
                this.selectedTestCases.delete(checkbox.dataset.testcaseId);
            });
        }
        
        this.updateSelectionUI();
    }

    toggleTestCaseSelection(checkbox) {
        const testCaseId = checkbox.dataset.testcaseId;
        
        if (checkbox.checked) {
            this.selectedTestCases.add(testCaseId);
        } else {
            this.selectedTestCases.delete(testCaseId);
        }
        
        this.updateSelectionUI();
    }

    updateSelectionUI() {
        const selectedCount = this.selectedTestCases.size;
        const totalCount = this.testCases.length;
        
        // Update selection count
        const countElement = document.getElementById('selection-count');
        if (countElement) {
            countElement.textContent = `${selectedCount} selected`;
        }
        
        // Update select all checkbox
        const selectAllCheckbox = document.getElementById('select-all-testcases');
        if (selectAllCheckbox) {
            selectAllCheckbox.checked = selectedCount === totalCount && totalCount > 0;
            selectAllCheckbox.indeterminate = selectedCount > 0 && selectedCount < totalCount;
        }
        
        // Update delete button
        const deleteButton = document.getElementById('delete-selected-testcases');
        if (deleteButton) {
            deleteButton.disabled = selectedCount === 0;
        }
    }

    async deleteSelectedTestCases() {
        if (this.selectedTestCases.size === 0) return;
        
        const confirmed = await this.showConfirmDialog(
            'Delete Selected Test Cases',
            `Are you sure you want to delete ${this.selectedTestCases.size} selected test case(s)? This action cannot be undone.`
        );
        
        if (!confirmed) return;
        
        try {
            const response = await fetch('/delete-testcases', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    testcase_ids: Array.from(this.selectedTestCases)
                })
            });
            
            const data = await response.json();
            
            if (data.success) {
                this.testCases = data.test_cases;
                this.selectedTestCases.clear();
                this.renderTestCases();
                this.showNotification(data.message, 'success');
            } else {
                this.showNotification(data.message || 'Failed to delete test cases', 'error');
            }
        } catch (error) {
            console.error('Error deleting test cases:', error);
            this.showNotification('Error deleting test cases', 'error');
        }
    }

    async deleteTestCase(testCaseId) {
        const testCase = this.testCases.find(tc => tc.id === testCaseId);
        if (!testCase) return;
        
        const confirmed = await this.showConfirmDialog(
            'Delete Test Case',
            `Are you sure you want to delete "${testCase.title}"? This action cannot be undone.`
        );
        
        if (!confirmed) return;
        
        try {
            const response = await fetch('/delete-testcases', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    testcase_ids: [testCaseId]
                })
            });
            
            const data = await response.json();
            
            if (data.success) {
                this.testCases = data.test_cases;
                this.selectedTestCases.delete(testCaseId);
                this.renderTestCases();
                this.showNotification(data.message, 'success');
            } else {
                this.showNotification(data.message || 'Failed to delete test case', 'error');
            }
        } catch (error) {
            console.error('Error deleting test case:', error);
            this.showNotification('Error deleting test case', 'error');
        }
    }

    editTestCase(testCaseId) {
        console.log('editTestCase called with ID:', testCaseId);
        console.log('Available test cases:', this.testCases);
        const testCase = this.testCases.find(tc => tc.id === testCaseId);
        console.log('Found test case:', testCase);
        if (!testCase) {
            console.error('Test case not found with ID:', testCaseId);
            return;
        }
        
        this.editingTestCase = { ...testCase };
        this.showEditModal(testCase);
    }

    showEditModal(testCase) {
        console.log('showEditModal called with testCase:', testCase);
        const modal = document.getElementById('edit-testcase-modal');
        if (!modal) {
            console.log('Modal not found, creating it...');
            this.createEditModal();
            return this.showEditModal(testCase);
        }
        
        // Populate form
        console.log('Populating form fields...');
        document.getElementById('edit-testcase-title').value = testCase.title || '';
        document.getElementById('edit-testcase-description').value = testCase.description || '';
        
        // Handle priority field - check if it's a select or input
        const priorityField = document.getElementById('edit-testcase-priority');
        if (priorityField) {
            priorityField.value = testCase.priority || 'Medium';
        }
        
        // Handle test type field - check if it's a select or input  
        const testTypeField = document.getElementById('edit-testcase-test-type');
        if (testTypeField) {
            testTypeField.value = testCase.test_type || 'Functional';
        }
        
        document.getElementById('edit-testcase-preconditions').value = testCase.preconditions || '';
        document.getElementById('edit-testcase-expected-result').value = testCase.expected_result || '';
        document.getElementById('edit-testcase-test-data').value = testCase.test_data || '';
        
        // Show modal first
        modal.classList.remove('hidden');
        document.body.classList.add('overflow-hidden');
        
        // Populate test steps after modal is shown (with a small delay to ensure DOM is ready)
        setTimeout(() => {
            console.log('About to render test steps:', testCase.test_steps);
            this.renderTestStepsEditor(testCase.test_steps);
        }, 100);
    }

    createEditModal() {
        console.log('Creating edit modal for test cases...');
        const modalHtml = `
            <div id="edit-testcase-modal" class="fixed inset-0 bg-black bg-opacity-50 z-50 hidden">
                <div class="flex items-center justify-center min-h-screen p-4">
                    <div class="bg-white rounded-lg max-w-4xl w-full max-h-screen overflow-y-auto">
                        <div class="p-6">
                            <div class="flex items-center justify-between mb-4">
                                <h2 class="text-xl font-semibold text-gray-900">Edit Test Case</h2>
                                <button id="close-testcase-modal-btn" class="text-gray-400 hover:text-gray-600">
                                    <i class="fas fa-times"></i>
                                </button>
                            </div>
                            
                            <form id="edit-testcase-form" class="space-y-4">
                                <div>
                                    <label class="block text-sm font-medium text-gray-700 mb-1">Title</label>
                                    <input type="text" id="edit-testcase-title" class="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-blue-500 focus:border-blue-500" required>
                                </div>
                                
                                <div>
                                    <label class="block text-sm font-medium text-gray-700 mb-1">Description</label>
                                    <textarea id="edit-testcase-description" rows="3" class="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-blue-500 focus:border-blue-500" required></textarea>
                                </div>
                                
                                <div class="grid grid-cols-3 gap-4">
                                    <div>
                                        <label class="block text-sm font-medium text-gray-700 mb-1">Priority</label>
                                        <select id="edit-testcase-priority" class="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-blue-500 focus:border-blue-500">
                                            <option value="High">High</option>
                                            <option value="Medium">Medium</option>
                                            <option value="Low">Low</option>
                                            <option value="Critical">Critical</option>
                                        </select>
                                    </div>
                                    <div>
                                        <label class="block text-sm font-medium text-gray-700 mb-1">Test Type</label>
                                        <select id="edit-testcase-test-type" class="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-blue-500 focus:border-blue-500">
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
                                    <div>
                                        <label class="block text-sm font-medium text-gray-700 mb-1">Test Data</label>
                                        <input type="text" id="edit-testcase-test-data" class="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-blue-500 focus:border-blue-500">
                                    </div>
                                </div>
                                
                                <div>
                                    <label class="block text-sm font-medium text-gray-700 mb-1">Preconditions</label>
                                    <textarea id="edit-testcase-preconditions" rows="2" class="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-blue-500 focus:border-blue-500" required></textarea>
                                </div>
                                
                                <div>
                                    <label class="block text-sm font-medium text-gray-700 mb-1">Expected Result</label>
                                    <textarea id="edit-testcase-expected-result" rows="2" class="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-blue-500 focus:border-blue-500" required></textarea>
                                </div>
                                
                                <div>
                                    <div class="flex items-center justify-between mb-2">
                                        <label class="block text-sm font-medium text-gray-700">Test Steps</label>
                                        <div class="space-x-2">
                                            <button type="button" id="debug-test-steps-btn" class="px-3 py-1 text-sm bg-red-600 text-white rounded hover:bg-red-700">
                                                <i class="fas fa-bug mr-1"></i>Debug Steps
                                            </button>
                                            <button type="button" id="add-test-step-btn" class="px-3 py-1 text-sm bg-blue-600 text-white rounded hover:bg-blue-700">
                                                <i class="fas fa-plus mr-1"></i>Add Step
                                            </button>
                                        </div>
                                    </div>
                                    <div id="test-steps-container" class="space-y-2">
                                        <!-- Test steps will be rendered here -->
                                    </div>
                                </div>
                                
                                <div class="flex justify-end space-x-3 pt-4">
                                    <button type="button" id="cancel-testcase-edit-btn" class="px-4 py-2 text-gray-700 bg-gray-200 rounded-lg hover:bg-gray-300">
                                        Cancel
                                    </button>
                                    <button type="submit" id="save-testcase-btn" class="px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700">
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

    renderTestStepsEditor(steps) {
        console.log('renderTestStepsEditor called with steps:', steps);
        const container = document.getElementById('test-steps-container');
        console.log('test-steps-container found:', container);
        if (!container) {
            console.error('test-steps-container not found!');
            // Try to find it in a different way
            const allContainers = document.querySelectorAll('[id*="test-steps"]');
            console.log('Found containers with test-steps in ID:', allContainers);
            return;
        }
        
        if (!steps || !Array.isArray(steps) || steps.length === 0) {
            console.error('Invalid or empty steps data:', steps);
            console.log('Creating default test step...');
            steps = [{
                step_no: 1,
                action: "Enter action description",
                expected: "Enter expected result"
            }];
        }
        
        // Escape HTML to prevent XSS and handle special characters
        const escapeHtml = (text) => {
            const div = document.createElement('div');
            div.textContent = text;
            return div.innerHTML;
        };
        
        const stepsHtml = steps.map((step, index) => `
            <div class="test-step-item border border-gray-200 rounded-lg p-3">
                <div class="flex items-center justify-between mb-2">
                    <span class="text-sm font-medium text-gray-700">Step ${index + 1}</span>
                    <button type="button" class="remove-test-step-btn text-red-600 hover:text-red-800" data-step-index="${index}">
                        <i class="fas fa-trash text-sm"></i>
                    </button>
                </div>
                <div class="space-y-2">
                    <input type="text" class="test-step-action w-full px-3 py-2 border border-gray-300 rounded focus:ring-blue-500 focus:border-blue-500" 
                           placeholder="Action to perform" value="${escapeHtml(step.action || '')}" required>
                    <input type="text" class="test-step-expected w-full px-3 py-2 border border-gray-300 rounded focus:ring-blue-500 focus:border-blue-500" 
                           placeholder="Expected result" value="${escapeHtml(step.expected || '')}" required>
                </div>
            </div>
        `).join('');
        
        console.log('Generated steps HTML length:', stepsHtml.length);
        console.log('First 200 chars of HTML:', stepsHtml.substring(0, 200));
        container.innerHTML = stepsHtml;
        console.log('Test steps rendered successfully. Container children count:', container.children.length);
    }

    addTestStep() {
        const container = document.getElementById('test-steps-container');
        if (!container) return;
        
        const stepCount = container.children.length + 1;
        const stepHtml = `
            <div class="test-step-item border border-gray-200 rounded-lg p-3">
                <div class="flex items-center justify-between mb-2">
                    <span class="text-sm font-medium text-gray-700">Step ${stepCount}</span>
                    <button type="button" class="remove-test-step-btn text-red-600 hover:text-red-800" data-step-index="${stepCount - 1}">
                        <i class="fas fa-trash text-sm"></i>
                    </button>
                </div>
                <div class="space-y-2">
                    <input type="text" class="test-step-action w-full px-3 py-2 border border-gray-300 rounded focus:ring-blue-500 focus:border-blue-500" 
                           placeholder="Action to perform" required>
                    <input type="text" class="test-step-expected w-full px-3 py-2 border border-gray-300 rounded focus:ring-blue-500 focus:border-blue-500" 
                           placeholder="Expected result" required>
                </div>
            </div>
        `;
        
        container.insertAdjacentHTML('beforeend', stepHtml);
        this.updateStepNumbers();
    }

    removeTestStep(button) {
        const stepItem = button.closest('.test-step-item');
        if (stepItem) {
            stepItem.remove();
            this.updateStepNumbers();
        }
    }

    updateStepNumbers() {
        const stepItems = document.querySelectorAll('.test-step-item');
        stepItems.forEach((item, index) => {
            const stepLabel = item.querySelector('.text-sm.font-medium');
            if (stepLabel) {
                stepLabel.textContent = `Step ${index + 1}`;
            }
            const removeBtn = item.querySelector('.remove-test-step-btn');
            if (removeBtn) {
                removeBtn.dataset.stepIndex = index;
            }
        });
    }

    debugTestSteps() {
        console.log('=== DEBUG TEST STEPS ===');
        console.log('Current editing test case:', this.editingTestCase);
        
        if (this.editingTestCase && this.editingTestCase.test_steps) {
            console.log('Test steps from editing test case:', this.editingTestCase.test_steps);
            console.log('Attempting to re-render test steps...');
            this.renderTestStepsEditor(this.editingTestCase.test_steps);
        } else {
            console.log('No test steps found, creating sample steps...');
            const sampleSteps = [
                { step_no: 1, action: "Sample action 1", expected: "Sample expected 1" },
                { step_no: 2, action: "Sample action 2", expected: "Sample expected 2" }
            ];
            this.renderTestStepsEditor(sampleSteps);
        }
        console.log('=== END DEBUG ===');
    }

    async saveTestCaseEdit() {
        if (!this.editingTestCase) return;
        
        const formData = {
            title: document.getElementById('edit-testcase-title').value.trim(),
            description: document.getElementById('edit-testcase-description').value.trim(),
            priority: document.getElementById('edit-testcase-priority').value,
            test_type: document.getElementById('edit-testcase-test-type').value,
            preconditions: document.getElementById('edit-testcase-preconditions').value.trim(),
            expected_result: document.getElementById('edit-testcase-expected-result').value.trim(),
            test_data: document.getElementById('edit-testcase-test-data').value.trim()
        };
        
        // Collect test steps
        const stepItems = document.querySelectorAll('.test-step-item');
        const testSteps = [];
        
        stepItems.forEach((item, index) => {
            const action = item.querySelector('.test-step-action').value.trim();
            const expected = item.querySelector('.test-step-expected').value.trim();
            
            if (action && expected) {
                testSteps.push({
                    step_no: index + 1,
                    action: action,
                    expected: expected
                });
            }
        });
        
        // Validate form
        if (!formData.title || !formData.description || !formData.preconditions || !formData.expected_result || testSteps.length === 0) {
            this.showNotification('Please fill in all required fields and add at least one test step', 'error');
            return;
        }
        
        // Update the test case
        const updatedTestCase = {
            ...this.editingTestCase,
            ...formData,
            test_steps: testSteps
        };
        
        // Update in test cases array
        const index = this.testCases.findIndex(tc => tc.id === this.editingTestCase.id);
        if (index !== -1) {
            this.testCases[index] = updatedTestCase;
        }
        
        try {
            const response = await fetch('/update-testcases', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    test_cases: this.testCases
                })
            });
            
            const data = await response.json();
            
            if (data.success) {
                this.hideEditModal();
                this.renderTestCases();
                this.showNotification(data.message, 'success');
            } else {
                this.showNotification(data.message || 'Failed to update test case', 'error');
            }
        } catch (error) {
            console.error('Error updating test case:', error);
            this.showNotification('Error updating test case', 'error');
        }
    }

    cancelTestCaseEdit() {
        this.hideEditModal();
    }

    hideEditModal() {
        const modal = document.getElementById('edit-testcase-modal');
        if (modal) {
            modal.classList.add('hidden');
            document.body.classList.remove('overflow-hidden');
        }
        this.editingTestCase = null;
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
        const selectedCount = this.selectedTestCases.size;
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
                selectionInfo.textContent = `${selectedCount} test case${selectedCount > 1 ? 's' : ''} selected`;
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

    toggleTestCaseSelection(testCaseId) {
        if (this.selectedTestCases.has(testCaseId)) {
            this.selectedTestCases.delete(testCaseId);
        } else {
            this.selectedTestCases.add(testCaseId);
        }
        this.updateSelectionUI();
        this.updateTestCaseCheckboxes();
    }

    selectAllTestCases() {
        if (this.selectedTestCases.size === this.testCases.length) {
            // Deselect all
            this.selectedTestCases.clear();
        } else {
            // Select all
            this.testCases.forEach(testCase => {
                this.selectedTestCases.add(testCase.id);
            });
        }
        this.updateSelectionUI();
        this.updateTestCaseCheckboxes();
    }

    updateTestCaseCheckboxes() {
        this.testCases.forEach(testCase => {
            const checkbox = document.querySelector(`input[data-testcase-id="${testCase.id}"]`);
            if (checkbox) {
                checkbox.checked = this.selectedTestCases.has(testCase.id);
            }
        });
    }

    clearSelection() {
        this.selectedTestCases.clear();
        this.updateSelectionUI();
        this.updateTestCaseCheckboxes();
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

    async uploadToJira() {
        if (this.selectedTestCases.size === 0) {
            this.showNotification('Please select test cases to upload', 'error');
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
                    items: Array.from(this.selectedTestCases),
                    item_type: 'test_cases'
                })
            });

            const data = await response.json();
            if (data.success) {
                this.showJiraResults(data);
                this.selectedTestCases.clear();
                this.updateSelectionUI();
                this.updateTestCaseCheckboxes();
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
}

// Initialize when DOM is loaded
document.addEventListener('DOMContentLoaded', () => {
    if (document.getElementById('testcases-container')) {
        new TestCaseManager();
    }
});
