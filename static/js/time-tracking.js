/**
 * Time Tracking JavaScript Module
 * Handles time tracking modal functionality and employee management
 */

// Global variables for time tracking
let modalEmployeesData = [];
let modalStatsData = {};

// Initialize time tracking functionality when DOM is loaded
document.addEventListener('DOMContentLoaded', function() {
    initializeTimeTracking();
});

function initializeTimeTracking() {
    const timeTrackingModal = document.getElementById('timeTrackingModal');
    const modalRefreshBtn = document.getElementById('modalRefreshDataBtn');
    const modalQuickActionEmployee = document.getElementById('modalQuickActionEmployee');
    const modalQuickClockInBtn = document.getElementById('modalQuickClockInBtn');
    const modalQuickClockOutBtn = document.getElementById('modalQuickClockOutBtn');
    const modalEmployeeSearch = document.getElementById('modalEmployeeSearch');
    
    if (!timeTrackingModal) return; // Exit if modal doesn't exist
    
    // Load data when modal is shown
    timeTrackingModal.addEventListener('shown.bs.modal', function () {
        loadModalTimeTrackingData();
    });
    
    // Event listeners
    if (modalRefreshBtn) modalRefreshBtn.addEventListener('click', loadModalTimeTrackingData);
    if (modalQuickActionEmployee) modalQuickActionEmployee.addEventListener('change', updateModalQuickActionButtons);
    if (modalQuickClockInBtn) modalQuickClockInBtn.addEventListener('click', () => modalQuickClockAction('in'));
    if (modalQuickClockOutBtn) modalQuickClockOutBtn.addEventListener('click', () => modalQuickClockAction('out'));
    if (modalEmployeeSearch) modalEmployeeSearch.addEventListener('input', filterModalEmployees);
}

function loadModalTimeTrackingData() {
    showModalLoading();
    
    // Load statistics
    fetch('/api/time/stats')
        .then(response => response.json())
        .then(data => {
            if (data.success) {
                updateModalStatistics(data.stats);
                modalStatsData = data.stats;
            }
        })
        .catch(error => {
            console.error('Error loading stats:', error);
            showTimeTrackingMessage('Failed to load statistics', 'warning');
        });
    
    // Load employees
    fetch('/api/time/employees')
        .then(response => response.json())
        .then(data => {
            if (data.success) {
                modalEmployeesData = data.employees;
                displayModalEmployees(modalEmployeesData);
                updateModalQuickActionDropdown(modalEmployeesData);
                hideModalLoading();
            } else {
                showTimeTrackingMessage(data.message || 'Failed to load employee data', 'danger');
                hideModalLoading();
            }
        })
        .catch(error => {
            console.error('Error loading employees:', error);
            showTimeTrackingMessage('An error occurred while loading employee data', 'danger');
            hideModalLoading();
        });
}

function updateModalStatistics(stats) {
    const elements = {
        modalTotalEmployees: stats.total_employees,
        modalClockedInCount: stats.currently_clocked_in,
        modalPayPeriodHours: stats.total_pay_period_hours + 'h',
        modalTotalHours: stats.total_all_time_hours + 'h'
    };
    
    Object.entries(elements).forEach(([id, value]) => {
        const element = document.getElementById(id);
        if (element) element.textContent = value;
    });
}

function displayModalEmployees(employees) {
    const tbody = document.getElementById('modalEmployeeTableBody');
    if (!tbody) return;
    
    if (employees.length === 0) {
        tbody.innerHTML = `
            <tr>
                <td colspan="5" class="text-center py-4 text-muted">
                    <i class="bi bi-inbox"></i> No employees found
                </td>
            </tr>
        `;
        return;
    }
    
    tbody.innerHTML = employees.map(emp => {
        const statusBadge = emp.is_clocked_in 
            ? '<span class="badge bg-success"><i class="bi bi-play-fill"></i> Clocked In</span>'
            : '<span class="badge bg-secondary"><i class="bi bi-stop-fill"></i> Clocked Out</span>';
        
        const currentShift = emp.is_clocked_in 
            ? `<span class="text-success">${emp.current_shift_formatted}</span>`
            : '<span class="text-muted">-</span>';
        
        const actionBtn = emp.is_clocked_in
            ? `<button class="btn btn-sm btn-danger" onclick="modalClockAction('${escapeHtml(emp.name)}', 'out')">
                 <i class="bi bi-stop-fill"></i> Clock Out
               </button>`
            : `<button class="btn btn-sm btn-success" onclick="modalClockAction('${escapeHtml(emp.name)}', 'in')">
                 <i class="bi bi-play-fill"></i> Clock In
               </button>`;
        
        return `
            <tr data-employee-name="${emp.name.toLowerCase()}">
                <td>
                    <div>
                        <strong class="text-light">${escapeHtml(emp.name)}</strong>
                        ${emp.discord_username ? `<br><small class="text-muted">@${escapeHtml(emp.discord_username)}</small>` : ''}
                    </div>
                </td>
                <td>${statusBadge}</td>
                <td>${currentShift}</td>
                <td>
                    <strong>${emp.pay_period_hours}h</strong>
                    <br><small class="text-muted">${emp.pay_period_time_formatted}</small>
                </td>
                <td>${actionBtn}</td>
            </tr>
        `;
    }).join('');
}

function updateModalQuickActionDropdown(employees) {
    const select = document.getElementById('modalQuickActionEmployee');
    if (!select) return;
    
    select.innerHTML = '<option value="">Select Employee...</option>';
    
    employees.forEach(emp => {
        const option = document.createElement('option');
        option.value = emp.name;
        option.textContent = emp.name;
        option.dataset.clockedIn = emp.is_clocked_in;
        select.appendChild(option);
    });
}

function updateModalQuickActionButtons() {
    const select = document.getElementById('modalQuickActionEmployee');
    const modalQuickClockInBtn = document.getElementById('modalQuickClockInBtn');
    const modalQuickClockOutBtn = document.getElementById('modalQuickClockOutBtn');
    
    if (!select || !modalQuickClockInBtn || !modalQuickClockOutBtn) return;
    
    const selectedOption = select.options[select.selectedIndex];
    
    if (select.value) {
        const isClockedIn = selectedOption.dataset.clockedIn === 'true';
        modalQuickClockInBtn.disabled = isClockedIn;
        modalQuickClockOutBtn.disabled = !isClockedIn;
    } else {
        modalQuickClockInBtn.disabled = true;
        modalQuickClockOutBtn.disabled = true;
    }
}

function modalQuickClockAction(action) {
    const employeeName = document.getElementById('modalQuickActionEmployee')?.value;
    if (employeeName) {
        modalClockAction(employeeName, action);
    }
}

function modalClockAction(employeeName, action) {
    console.log(`⏰ ${action === 'in' ? 'Clocking in' : 'Clocking out'} ${employeeName}`);
    
    fetch(`/api/time/clock-${action}`, {
        method: 'POST',
        credentials: 'include',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify({
            employee_name: employeeName
        })
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            showTimeTrackingMessage(
                `✅ ${employeeName} ${action === 'in' ? 'clocked in' : 'clocked out'} successfully!`, 
                'success'
            );
            
            // Refresh data after successful action
            setTimeout(() => loadModalTimeTrackingData(), 1000);
        } else {
            showTimeTrackingMessage(
                `❌ Failed to ${action === 'in' ? 'clock in' : 'clock out'} ${employeeName}: ${data.message}`, 
                'danger'
            );
        }
    })
    .catch(error => {
        console.error(`❌ Time tracking ${action} error:`, error);
        showTimeTrackingMessage(
            `❌ Error ${action === 'in' ? 'clocking in' : 'clocking out'} ${employeeName}`, 
            'danger'
        );
    });
}

function filterModalEmployees() {
    const modalEmployeeSearch = document.getElementById('modalEmployeeSearch');
    if (!modalEmployeeSearch) return;
    
    const searchTerm = modalEmployeeSearch.value.toLowerCase();
    const filteredEmployees = modalEmployeesData.filter(emp => 
        emp.name.toLowerCase().includes(searchTerm) ||
        (emp.discord_username && emp.discord_username.toLowerCase().includes(searchTerm))
    );
    displayModalEmployees(filteredEmployees);
}

function showModalLoading() {
    const tbody = document.getElementById('modalEmployeeTableBody');
    if (!tbody) return;
    
    tbody.innerHTML = `
        <tr>
            <td colspan="5" class="text-center py-4">
                <div class="spinner-border text-success" role="status">
                    <span class="visually-hidden">Loading...</span>
                </div>
                <p class="mt-2 text-muted">Loading employee data...</p>
            </td>
        </tr>
    `;
}

function hideModalLoading() {
    // Loading is hidden when data is displayed
}

function showTimeTrackingMessage(message, type = 'info') {
    const container = document.getElementById('timeTrackingMessages');
    if (!container) return;
    
    const alertDiv = document.createElement('div');
    alertDiv.className = `alert alert-${type} alert-dismissible fade show`;
    alertDiv.innerHTML = `
        ${message}
        <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
    `;
    
    container.appendChild(alertDiv);
    
    // Auto-dismiss after 5 seconds
    setTimeout(() => {
        if (alertDiv.parentNode) {
            alertDiv.remove();
        }
    }, 5000);
}

// Utility function for HTML escaping
function escapeHtml(text) {
    const map = {
        '&': '&amp;',
        '<': '&lt;',
        '>': '&gt;',
        '"': '&quot;',
        "'": '&#039;'
    };
    return text.replace(/[&<>"']/g, function(m) { return map[m]; });
}
