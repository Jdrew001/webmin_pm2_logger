#!/usr/bin/perl
use strict;
use warnings;
use WebminCore;
use JSON;

&init_config();
&ui_print_header(undef, "PM2 Process Manager", "", undef, 1, 1);

# Add custom CSS and JavaScript
print <<'EOF';
<style>
.pm2-container {
    max-width: 100%;
    margin: 0 auto;
    padding: 0 20px;
}

.stats-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
    gap: 16px;
    margin: 20px 0;
}

.stat-card {
    background: linear-gradient(135deg, #2c3e50 0%, #34495e 100%);
    border: 1px solid #34495e;
    border-radius: 12px;
    padding: 20px;
    text-align: center;
    color: #ecf0f1;
    box-shadow: 0 4px 15px rgba(0,0,0,0.3);
    transition: transform 0.2s, box-shadow 0.2s;
}

.stat-card:hover {
    transform: translateY(-2px);
    box-shadow: 0 6px 20px rgba(0,0,0,0.4);
}

.stat-number {
    font-size: 28px;
    font-weight: bold;
    color: #ecf0f1;
    display: block;
    text-shadow: 0 1px 3px rgba(0,0,0,0.5);
}

.stat-label {
    font-size: 14px;
    color: rgba(236,240,241,0.8);
    margin-top: 8px;
    font-weight: 500;
}

.stat-card.online { 
    background: linear-gradient(135deg, #27ae60 0%, #2ecc71 100%);
    border-color: #27ae60;
}
.stat-card.stopped { 
    background: linear-gradient(135deg, #c0392b 0%, #e74c3c 100%);
    border-color: #c0392b;
}
.stat-card.cpu { 
    background: linear-gradient(135deg, #2980b9 0%, #3498db 100%);
    border-color: #2980b9;
}
.stat-card.memory { 
    background: linear-gradient(135deg, #8e44ad 0%, #9b59b6 100%);
    border-color: #8e44ad;
}
.stat-card.restarts {
    background: linear-gradient(135deg, #d35400 0%, #e67e22 100%);
    border-color: #d35400;
}

.growl-notification {
    position: fixed;
    top: 20px;
    right: 20px;
    background: #28a745;
    color: white;
    padding: 12px 20px;
    border-radius: 6px;
    box-shadow: 0 4px 12px rgba(0,0,0,0.2);
    z-index: 9999;
    opacity: 0;
    transform: translateX(100%);
    transition: all 0.3s ease;
}

.growl-notification.show {
    opacity: 1;
    transform: translateX(0);
}

.growl-notification.error {
    background: #dc3545;
}

.pm2-actions {
    display: inline-flex;
    gap: 8px;
    flex-wrap: wrap;
}

.pm2-btn {
    padding: 4px 8px;
    font-size: 12px;
    border: 1px solid #ddd;
    border-radius: 4px;
    background: #f8f9fa;
    color: #333;
    text-decoration: none;
    cursor: pointer;
    transition: all 0.2s;
}

.pm2-btn:hover {
    background: #e9ecef;
    text-decoration: none;
}

.pm2-btn.btn-primary {
    background: #007bff;
    border-color: #007bff;
    color: white;
}

.pm2-btn.btn-primary:hover {
    background: #0056b3;
    border-color: #0056b3;
}

.pm2-btn.btn-success {
    background: #28a745;
    border-color: #28a745;
    color: white;
}

.pm2-btn.btn-success:hover {
    background: #1e7e34;
    border-color: #1e7e34;
}

.pm2-btn.btn-warning {
    background: #ffc107;
    border-color: #ffc107;
    color: #212529;
}

.pm2-btn.btn-warning:hover {
    background: #e0a800;
    border-color: #e0a800;
}

.pm2-btn.btn-danger {
    background: #dc3545;
    border-color: #dc3545;
    color: white;
}

.pm2-btn.btn-danger:hover {
    background: #c82333;
    border-color: #c82333;
}

.pm2-btn.btn-info {
    background: #17a2b8;
    border-color: #17a2b8;
    color: white;
}

.pm2-btn.btn-info:hover {
    background: #138496;
    border-color: #138496;
}

.pm2-btn.btn-secondary {
    background: #6c757d;
    border-color: #6c757d;
    color: white;
}

.pm2-btn.btn-secondary:hover {
    background: #5a6268;
    border-color: #5a6268;
}

.raw-status-container {
    background: #1e1e1e;
    border-radius: 8px;
    padding: 16px;
    margin: 16px 0;
    font-family: 'Courier New', monospace;
    color: #f8f8f2;
    overflow-x: auto;
}

.raw-status-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 12px;
    padding-bottom: 8px;
    border-bottom: 1px solid #444;
}

.raw-status-title {
    font-weight: bold;
    color: #50fa7b;
}

.raw-status-content {
    white-space: pre;
    font-size: 13px;
    line-height: 1.4;
}

.log-panel {
    background: #1e1e1e;
    border-radius: 8px;
    margin: 16px 0;
    overflow: hidden;
    max-height: 0;
    opacity: 0;
    transition: all 0.4s ease-in-out;
}

.log-panel.active {
    max-height: 500px;
    opacity: 1;
    border: 1px solid #444;
}

.log-panel-header {
    background: #333;
    padding: 12px 16px;
    display: flex;
    justify-content: space-between;
    align-items: center;
    border-bottom: 1px solid #444;
}

.log-panel-title {
    color: #50fa7b;
    font-weight: bold;
    margin: 0;
}

.log-panel-close {
    background: #dc3545;
    color: white;
    border: none;
    padding: 4px 8px;
    border-radius: 4px;
    cursor: pointer;
    font-size: 12px;
}

.log-panel-close:hover {
    background: #c82333;
}

.log-panel-content {
    padding: 16px;
    max-height: 400px;
    overflow-y: auto;
    font-family: 'Courier New', monospace;
    font-size: 13px;
    line-height: 1.4;
    color: #f8f8f2;
    white-space: pre-wrap;
    background: #2d2d2d;
}

.log-panel-content pre {
    margin: 0;
    padding: 0;
    background: transparent;
    border: none;
    color: inherit;
    font-family: inherit;
    font-size: inherit;
    line-height: inherit;
    white-space: pre-wrap;
    word-wrap: break-word;
}

.log-loading {
    text-align: center;
    padding: 20px;
    color: #6c757d;
    font-family: Arial, sans-serif;
}

.log-loading::after {
    content: '';
    display: inline-block;
    width: 16px;
    height: 16px;
    margin-left: 8px;
    border: 2px solid #6c757d;
    border-top: 2px solid transparent;
    border-radius: 50%;
    animation: spin 1s linear infinite;
}

@keyframes spin {
    0% { transform: rotate(0deg); }
    100% { transform: rotate(360deg); }
}

.status-indicator {
    display: inline-block;
    width: 8px;
    height: 8px;
    border-radius: 50%;
    margin-right: 6px;
}

.status-online { background-color: #28a745; }
.status-stopped { background-color: #dc3545; }
.status-error { background-color: #fd7e14; }

.process-row:hover {
    background-color: #f8f9fa;
}

.pm2-container table {
    width: 100%;
    border-collapse: collapse;
    margin: 16px 0;
    background: #2c3e50;
    border-radius: 8px;
    overflow: hidden;
    box-shadow: 0 4px 15px rgba(0,0,0,0.2);
}

.pm2-container table th {
    background: linear-gradient(135deg, #34495e 0%, #2c3e50 100%);
    color: #ecf0f1;
    padding: 16px 12px;
    text-align: left;
    border-bottom: 2px solid #34495e;
    font-weight: bold;
    font-size: 14px;
    text-transform: uppercase;
    letter-spacing: 0.5px;
}

.pm2-container table td {
    padding: 12px;
    text-align: left;
    border-bottom: 1px solid #34495e;
    vertical-align: middle;
    background: #2c3e50;
    color: #ecf0f1;
    transition: background-color 0.2s;
}

.pm2-container table tbody tr:hover {
    background: #34495e !important;
}

.pm2-container table tbody tr:hover td {
    background: #34495e;
    transform: scale(1.01);
}

@media (max-width: 768px) {
    .pm2-actions {
        flex-direction: column;
        align-items: stretch;
    }
    
    .pm2-btn {
        margin-bottom: 4px;
        text-align: center;
    }
    
    .raw-status-container {
        font-size: 11px;
    }
    
    .log-panel-content {
        font-size: 11px;
    }
}

/* Live update animations */
.stats-grid {
    animation: fadeIn 0.3s ease-in-out;
}

@keyframes fadeIn {
    from { opacity: 0.7; }
    to { opacity: 1; }
}

.pm2-container table tbody tr {
    animation: slideIn 0.2s ease-out;
}

@keyframes slideIn {
    from { 
        opacity: 0.8;
        transform: translateX(-5px);
    }
    to { 
        opacity: 1;
        transform: translateX(0);
    }
}

/* Pulse animation for live indicators */
.live-pulse {
    animation: pulse 2s infinite;
}

@keyframes pulse {
    0% { opacity: 1; }
    50% { opacity: 0.7; }
    100% { opacity: 1; }
}

/* View toggle buttons */
.view-toggle {
    display: flex;
    gap: 4px;
    border: 1px solid #34495e;
    border-radius: 6px;
    overflow: hidden;
    background: #2c3e50;
}

.view-toggle .pm2-btn {
    margin: 0;
    border: none;
    border-radius: 0;
    background: transparent;
    color: #ecf0f1;
    padding: 8px 16px;
    font-size: 12px;
    transition: all 0.2s;
}

.view-toggle .pm2-btn:hover {
    background: #34495e;
}

.view-toggle .pm2-btn.active-view {
    background: #3498db;
    color: white;
}

.view-toggle .pm2-btn.active-view:hover {
    background: #2980b9;
}

/* Content containers */
.content-view {
    transition: all 0.3s ease-in-out;
    opacity: 1;
    max-height: 2000px;
    overflow: hidden;
}

.content-view.hidden {
    opacity: 0;
    max-height: 0;
    margin: 0;
    padding: 0;
}

#rawStatusView {
    margin-top: 20px;
}
</style>

<script>
let currentLogPanel = null;
let autoRefreshInterval = null;
let rawStatusInterval = null;

// Start auto-refresh immediately when page loads
document.addEventListener('DOMContentLoaded', function() {
    // Initialize with first data load
    refreshProcessTable();
    refreshRawStatus();
    
    // Then start intervals
    startAutoRefresh();
    startRawStatusRefresh();
});

function showGrowl(message, type = 'success') {
    const growl = document.createElement('div');
    growl.className = 'growl-notification' + (type === 'error' ? ' error' : '');
    growl.textContent = message;
    document.body.appendChild(growl);
    
    setTimeout(() => growl.classList.add('show'), 100);
    setTimeout(() => {
        growl.classList.remove('show');
        setTimeout(() => document.body.removeChild(growl), 300);
    }, 3000);
}

function startAutoRefresh() {
    // Refresh every 2 seconds for true real-time updates
    autoRefreshInterval = setInterval(() => {
        refreshProcessTable();
    }, 2000);
}

function startRawStatusRefresh() {
    // Refresh raw status every 3 seconds
    rawStatusInterval = setInterval(() => {
        refreshRawStatus();
    }, 3000);
}

function refreshProcessTable() {
    // Use the dedicated API endpoint for faster updates
    fetch('./api-stats.cgi')
        .then(response => {
            if (!response.ok) {
                throw new Error('HTTP ' + response.status);
            }
            return response.json();
        })
        .then(data => {
            // Update stats cards
            updateStatsCards(data.stats);
            
            // Update process table
            updateProcessTable(data.processes);
            
            // Update timestamp indicator
            updateTimestamp();
        })
        .catch(error => {
            console.error('Error refreshing data:', error);
            // Fallback to full page refresh
            fallbackRefresh();
        });
}

function updateStatsCards(stats) {
    const statsGrid = document.querySelector('.stats-grid');
    if (statsGrid) {
        statsGrid.innerHTML = `
            <div class="stat-card online">
                <span class="stat-number">${stats.running_processes}</span>
                <div class="stat-label">Running</div>
            </div>
            <div class="stat-card stopped">
                <span class="stat-number">${stats.stopped_processes}</span>
                <div class="stat-label">Stopped</div>
            </div>
            <div class="stat-card cpu">
                <span class="stat-number">${stats.total_cpu}%</span>
                <div class="stat-label">Total CPU</div>
            </div>
            <div class="stat-card memory">
                <span class="stat-number">${stats.total_memory} MB</span>
                <div class="stat-label">Total Memory</div>
            </div>
            <div class="stat-card restarts">
                <span class="stat-number">${stats.total_restarts}</span>
                <div class="stat-label">Total Restarts</div>
            </div>
        `;
        
        // Add animation
        statsGrid.style.animation = 'fadeIn 0.3s ease-in-out';
    }
}

function updateProcessTable(processes) {
    const table = document.querySelector('#tableView .pm2-container table tbody');
    if (!table || processes.length === 0) return;
    
    table.innerHTML = '';
    
    processes.forEach(proc => {
        const row = document.createElement('tr');
        
        // Status with indicator
        let statusHtml = proc.status;
        if (proc.status === 'online') {
            statusHtml = `<span class="status-indicator status-online"></span><span style="color: #2ecc71; font-weight: bold;">${proc.status}</span>`;
        } else if (proc.status === 'stopped') {
            statusHtml = `<span class="status-indicator status-stopped"></span><span style="color: #e74c3c; font-weight: bold;">${proc.status}</span>`;
        } else if (proc.status === 'error' || proc.status === 'errored') {
            statusHtml = `<span class="status-indicator status-error"></span><span style="color: #f39c12; font-weight: bold;">${proc.status}</span>`;
        } else {
            statusHtml = `<span class="status-indicator"></span><span style="font-weight: bold;">${proc.status}</span>`;
        }
        
        // Actions
        const actions = `
            <div class="pm2-actions">
                <button class="pm2-btn btn-success" onclick="performAction('restart', '${proc.id}', '${proc.name}')">Restart</button>
                <button class="pm2-btn btn-warning" onclick="performAction('stop', '${proc.id}', '${proc.name}')">Stop</button>
                <button class="pm2-btn btn-primary" onclick="performAction('reload', '${proc.id}', '${proc.name}')">Reload</button>
                <button class="pm2-btn btn-danger" onclick="performAction('delete', '${proc.id}', '${proc.name}')">Delete</button>
                <button class="pm2-btn btn-info" onclick="showLogs('${proc.id}', '${proc.name}')">Logs</button>
            </div>
        `;
        
        row.innerHTML = `
            <td>${proc.id}</td>
            <td>${proc.name}</td>
            <td>${statusHtml}</td>
            <td>${proc.cpu}%</td>
            <td>${proc.memory} MB</td>
            <td>${proc.uptime}</td>
            <td>${proc.restarts}</td>
            <td>${actions}</td>
        `;
        
        table.appendChild(row);
    });
}

function updateTimestamp() {
    const liveIndicators = document.querySelectorAll('span:contains("● Live")');
    // Flash the live indicators to show update
    liveIndicators.forEach(indicator => {
        indicator.style.opacity = '0.5';
        setTimeout(() => {
            indicator.style.opacity = '1';
        }, 200);
    });
}

function fallbackRefresh() {
    // Fallback to full page refresh if API fails
    fetch(window.location.href)
        .then(response => response.text())
        .then(data => {
            const parser = new DOMParser();
            const doc = parser.parseFromString(data, 'text/html');
            
            // Update the stats cards
            const newStats = doc.querySelector('.stats-grid');
            const currentStats = document.querySelector('.stats-grid');
            if (newStats && currentStats) {
                currentStats.innerHTML = newStats.innerHTML;
            }
            
            // Update the table in table view
            const newTable = doc.querySelector('#tableView table');
            const currentTable = document.querySelector('#tableView table');
            if (newTable && currentTable) {
                currentTable.innerHTML = newTable.innerHTML;
            }
        })
        .catch(error => {
            console.error('Fallback refresh also failed:', error);
        });
}

function refreshRawStatus() {
    fetch('./api-status.cgi')
        .then(response => {
            if (!response.ok) {
                throw new Error('HTTP ' + response.status);
            }
            return response.text();
        })
        .then(data => {
            // Update both raw status containers (if they exist)
            const rawStatus = document.querySelector('#rawStatusView .raw-status-content');
            if (rawStatus) {
                rawStatus.textContent = data;
            }
        })
        .catch(error => {
            console.error('Error refreshing raw status:', error);
            const rawStatus = document.querySelector('#rawStatusView .raw-status-content');
            if (rawStatus) {
                rawStatus.textContent = 'Error fetching status: ' + error.message;
            }
        });
}

function performAction(action, id, name) {
    if (action === 'delete' && !confirm('Are you sure you want to delete ' + (name || 'this process') + '?')) {
        return;
    }
    
    const title = 'Action Result: ' + action.toUpperCase();
    
    // If panel exists, update it; otherwise create it
    if (currentLogPanel) {
        const titleElement = currentLogPanel.querySelector('.log-panel-title');
        const contentElement = currentLogPanel.querySelector('.log-panel-content');
        
        titleElement.textContent = title;
        contentElement.innerHTML = '<div class="log-loading">Loading...</div>';
    } else {
        showLogPanel(title, '', true);
    }
    
    // Use the correct relative path
    const url = './action.cgi?action=' + encodeURIComponent(action) + '&id=' + encodeURIComponent(id);
    
    fetch(url)
        .then(response => {
            if (!response.ok) {
                throw new Error('HTTP ' + response.status + ': ' + response.statusText);
            }
            return response.text();
        })
        .then(data => {
            const parser = new DOMParser();
            const doc = parser.parseFromString(data, 'text/html');
            const textarea = doc.querySelector('textarea[name="result"]');
            const result = textarea ? textarea.value : 'Action completed';
            
            const content = currentLogPanel.querySelector('.log-panel-content');
            content.innerHTML = '<pre>' + result + '</pre>';
            
            // Show success notification
            showGrowl('Action "' + action + '" completed successfully!');
            
            // Force immediate refresh
            setTimeout(() => {
                refreshProcessTable();
            }, 1000);
        })
        .catch(error => {
            console.error('Action error:', error);
            const content = currentLogPanel.querySelector('.log-panel-content');
            content.innerHTML = '<div style="color: #dc3545;">Failed to perform action: ' + error.message + '</div>';
            showGrowl('Action failed: ' + error.message, 'error');
        });
}

function showLogs(id, name) {
    const title = name === 'all' ? 'All Process Logs' : 'Logs: ' + name + ' (ID: ' + id + ')';
    
    // If panel exists, update it; otherwise create it
    if (currentLogPanel) {
        const titleElement = currentLogPanel.querySelector('.log-panel-title');
        const contentElement = currentLogPanel.querySelector('.log-panel-content');
        
        titleElement.textContent = title;
        contentElement.innerHTML = '<div class="log-loading">Loading...</div>';
    } else {
        showLogPanel(title, '', true, id === 'all');
    }
    
    // Use the correct relative path
    const url = './simple-logs.cgi?id=' + encodeURIComponent(id) + '&name=' + encodeURIComponent(name) + '&lines=200';
    
    fetch(url)
        .then(response => {
            if (!response.ok) {
                throw new Error('HTTP ' + response.status + ': ' + response.statusText);
            }
            return response.text();
        })
        .then(logs => {
            const content = currentLogPanel.querySelector('.log-panel-content');
            content.innerHTML = '<pre>' + (logs || 'No logs available') + '</pre>';
            showGrowl('Logs loaded successfully!');
        })
        .catch(error => {
            console.error('Log fetch error:', error);
            const content = currentLogPanel.querySelector('.log-panel-content');
            content.innerHTML = '<div style="color: #dc3545;">Error loading logs: ' + error.message + '</div>';
            showGrowl('Error loading logs: ' + error.message, 'error');
        });
}

function showLogPanel(title, content, isLoading, isAllLogs = false) {
    // Close existing panel if open
    if (currentLogPanel) {
        closeLogPanel();
    }
    
    // Create new panel
    const panel = document.createElement('div');
    panel.className = 'log-panel';
    panel.innerHTML = `
        <div class="log-panel-header">
            <h4 class="log-panel-title">${title}</h4>
            <button class="log-panel-close" onclick="closeLogPanel()">Close</button>
        </div>
        <div class="log-panel-content">
            ${isLoading ? '<div class="log-loading">Loading...</div>' : content}
        </div>
    `;
    
    // Insert after the current active view
    let insertAfter;
    const tableView = document.getElementById('tableView');
    const rawView = document.getElementById('rawStatusView');
    
    if (!rawView.classList.contains('hidden')) {
        insertAfter = rawView;
    } else {
        insertAfter = tableView;
    }
    
    if (insertAfter) {
        insertAfter.parentNode.insertBefore(panel, insertAfter.nextSibling);
    }
    
    currentLogPanel = panel;
    
    // Animate open
    setTimeout(() => {
        panel.classList.add('active');
    }, 10);
}

function closeLogPanel() {
    if (currentLogPanel) {
        currentLogPanel.classList.remove('active');
        setTimeout(() => {
            if (currentLogPanel && currentLogPanel.parentNode) {
                currentLogPanel.parentNode.removeChild(currentLogPanel);
            }
            currentLogPanel = null;
        }, 400);
    }
}

function switchToTableView() {
    console.log('Switching to table view');
    const tableView = document.getElementById('tableView');
    const rawView = document.getElementById('rawStatusView');
    const tableBtn = document.getElementById('tableViewBtn');
    const rawBtn = document.getElementById('rawViewBtn');
    
    console.log('Elements found:', {tableView, rawView, tableBtn, rawBtn});
    
    if (tableView && rawView && tableBtn && rawBtn) {
        // Show table view, hide raw view
        tableView.classList.remove('hidden');
        rawView.classList.add('hidden');
        
        // Update button states
        tableBtn.classList.add('active-view');
        tableBtn.classList.remove('btn-secondary');
        tableBtn.classList.add('btn-primary');
        
        rawBtn.classList.remove('active-view');
        rawBtn.classList.remove('btn-primary');
        rawBtn.classList.add('btn-secondary');
        
        console.log('Switched to table view');
    } else {
        console.log('Missing elements for table view switch');
    }
}

function switchToRawView() {
    console.log('Switching to raw view');
    const tableView = document.getElementById('tableView');
    const rawView = document.getElementById('rawStatusView');
    const tableBtn = document.getElementById('tableViewBtn');
    const rawBtn = document.getElementById('rawViewBtn');
    
    console.log('Elements found:', {tableView, rawView, tableBtn, rawBtn});
    
    if (tableView && rawView && tableBtn && rawBtn) {
        // Show raw view, hide table view
        rawView.classList.remove('hidden');
        tableView.classList.add('hidden');
        
        // Update button states
        rawBtn.classList.add('active-view');
        rawBtn.classList.remove('btn-secondary');
        rawBtn.classList.add('btn-primary');
        
        tableBtn.classList.remove('active-view');
        tableBtn.classList.remove('btn-primary');
        tableBtn.classList.add('btn-secondary');
        
        // Force refresh raw status when switching to it
        refreshRawStatus();
        
        console.log('Switched to raw view');
    } else {
        console.log('Missing elements for raw view switch');
    }
}
</script>

<div class="pm2-container">
EOF

# Get PM2 process list with detailed info first
my $pm2_list_json = `pm2 jlist 2>/dev/null`;
my @processes = ();
my $total_processes = 0;
my $running_processes = 0;
my $stopped_processes = 0;
my $total_cpu = 0;
my $total_memory = 0;
my $total_restarts = 0;

if ($pm2_list_json) {
    eval {
        @processes = @{decode_json($pm2_list_json)};
    };
    if ($@) {
        print "<div style='color: red;'>Error parsing PM2 data: $@</div>";
    }
}

# Calculate stats for monitoring
foreach my $proc (@processes) {
    $total_processes++;
    my $status = $proc->{pm2_env}->{status} // 'unknown';
    if ($status eq 'online') {
        $running_processes++;
    } else {
        $stopped_processes++;
    }
    $total_cpu += $proc->{monit}->{cpu} // 0;
    $total_memory += $proc->{monit}->{memory} // 0;
    $total_restarts += $proc->{pm2_env}->{restart_time} // 0;
}




print '<button class="pm2-btn btn-info" onclick="showLogs(\'all\', \'all\')">� All Logs</button>';
print '</div>';

# Real-time monitoring stats
if (@processes) {
    print &ui_subheading("System Overview");
    print '<div class="stats-grid">';
    print '<div class="stat-card online">';
    print '<span class="stat-number">' . $running_processes . '</span>';
    print '<div class="stat-label">Running</div>';
    print '</div>';
    print '<div class="stat-card stopped">';
    print '<span class="stat-number">' . $stopped_processes . '</span>';
    print '<div class="stat-label">Stopped</div>';
    print '</div>';
    print '<div class="stat-card cpu">';
    print '<span class="stat-number">' . sprintf("%.1f%%", $total_cpu) . '</span>';
    print '<div class="stat-label">Total CPU</div>';
    print '</div>';
    print '<div class="stat-card memory">';
    print '<span class="stat-number">' . sprintf("%.1f MB", $total_memory / 1024 / 1024) . '</span>';
    print '<div class="stat-label">Total Memory</div>';
    print '</div>';
    print '<div class="stat-card restarts">';
    print '<span class="stat-number">' . $total_restarts . '</span>';
    print '<div class="stat-label">Total Restarts</div>';
    print '</div>';
    print '</div>';
}

if (@processes) {
    print '<div style="display: flex; justify-content: space-between; align-items: center; margin: 20px 0 16px 0;">';
    print '<div style="display: flex; align-items: center; gap: 20px;">';
    print '<h3 style="margin: 0; color: #495057;">Process Status <span style="font-size: 14px; color: #28a745; font-weight: normal;" class="live-pulse">● Live</span></h3>';
    print '<div class="view-toggle">';
    print '<button id="tableViewBtn" class="pm2-btn btn-primary active-view" onclick="switchToTableView()">Table View</button>';
    print '<button id="rawViewBtn" class="pm2-btn btn-secondary" onclick="switchToRawView()">Raw Status</button>';
    print '</div>';
    print '</div>';
    print '<div class="pm2-actions">';
    print '<button class="pm2-btn btn-success" onclick="performAction(\'restart\', \'all\', \'all\')">Restart All</button>';
    print '<button class="pm2-btn btn-warning" onclick="performAction(\'stop\', \'all\', \'all\')">Stop All</button>';
    print '<button class="pm2-btn btn-primary" onclick="performAction(\'reload\', \'all\', \'all\')">Reload All</button>';
    print '<button class="pm2-btn btn-info" onclick="showLogs(\'all\', \'all\')">View All Logs</button>';
    print '</div>';
    print '</div>';
    
    # Create table headers
    my @headers = ("ID", "Name", "Status", "CPU", "Memory", "Uptime", "Restarts", "Actions");
    
    # Create container for table view
    print '<div id="tableView" class="content-view">';
    
    # Create table data
    my @table_data = ();
    
    foreach my $proc (@processes) {
        my $pm_id = $proc->{pm_id} // 'N/A';
        my $name = $proc->{name} // 'Unknown';
        my $status = $proc->{pm2_env}->{status} // 'unknown';
        my $cpu = $proc->{monit}->{cpu} // 0;
        my $memory = $proc->{monit}->{memory} // 0;
        my $uptime = $proc->{pm2_env}->{pm_uptime} // 0;
        my $restarts = $proc->{pm2_env}->{restart_time} // 0;
        
        # Format memory
        my $memory_mb = sprintf("%.1f MB", $memory / 1024 / 1024);
        
        # Format uptime
        my $uptime_str = "N/A";
        if ($uptime > 0) {
            my $uptime_seconds = (time() * 1000 - $uptime) / 1000;
            if ($uptime_seconds > 86400) {
                $uptime_str = sprintf("%.1fd", $uptime_seconds / 86400);
            } elsif ($uptime_seconds > 3600) {
                $uptime_str = sprintf("%.1fh", $uptime_seconds / 3600);
            } elsif ($uptime_seconds > 60) {
                $uptime_str = sprintf("%.1fm", $uptime_seconds / 60);
            } else {
                $uptime_str = sprintf("%.0fs", $uptime_seconds);
            }
        }
        
        # Create status with color and visual indicator
        my $status_html = $status;
        my $indicator_class = "status-indicator";
        if ($status eq 'online') {
            $status_html = "<span class='status-indicator status-online'></span><span style='color: #28a745; font-weight: bold;'>$status</span>";
        } elsif ($status eq 'stopped') {
            $status_html = "<span class='status-indicator status-stopped'></span><span style='color: #dc3545; font-weight: bold;'>$status</span>";
        } elsif ($status eq 'error' || $status eq 'errored') {
            $status_html = "<span class='status-indicator status-error'></span><span style='color: #fd7e14; font-weight: bold;'>$status</span>";
        } else {
            $status_html = "<span class='status-indicator'></span><span style='font-weight: bold;'>$status</span>";
        }
        
        # Create action buttons with improved styling and JavaScript handlers
        my $actions = '<div class="pm2-actions">';
        $actions .= '<button class="pm2-btn btn-success" onclick="performAction(\'restart\', \'' . $pm_id . '\', \'' . $name . '\')">Restart</button>';
        $actions .= '<button class="pm2-btn btn-warning" onclick="performAction(\'stop\', \'' . $pm_id . '\', \'' . $name . '\')">Stop</button>';
        $actions .= '<button class="pm2-btn btn-primary" onclick="performAction(\'reload\', \'' . $pm_id . '\', \'' . $name . '\')">Reload</button>';
        $actions .= '<button class="pm2-btn btn-danger" onclick="performAction(\'delete\', \'' . $pm_id . '\', \'' . $name . '\')">Delete</button>';
        $actions .= '<button class="pm2-btn btn-info" onclick="showLogs(\'' . $pm_id . '\', \'' . $name . '\')">Logs</button>';
        $actions .= '</div>';
        
        # Add row to table data
        push @table_data, [$pm_id, $name, $status_html, "${cpu}%", $memory_mb, $uptime_str, $restarts, $actions];
    }
    
    # Print the table using Webmin's table function
    print &ui_columns_table(\@headers, undef, \@table_data, undef, 0, undef, undef, undef);
    
    # Close table view container
    print '</div>';
    
    # Create raw status view (initially hidden)
    print '<div id="rawStatusView" class="content-view hidden">';
    # Raw PM2 status for reference - styled nicely
    my @status_lines = `pm2 status --no-color 2>/dev/null`;
    my $status_output = join("", @status_lines);
    
    print '<div class="raw-status-container">';
    print '<div class="raw-status-header">';
    print '<span class="raw-status-title">PM2 Process Status <span style="font-size: 14px; color: #28a745; font-weight: normal;" class="live-pulse">● Live</span></span>';
    print '</div>';
    print '<div class="raw-status-content">' . &html_escape($status_output) . '</div>';
    print '</div>';
    print '</div>';
    
} else {
    print &ui_subheading("No PM2 processes found");
    print "<p>Either PM2 is not installed or no processes are running.</p>";
}

# Remove the standalone Global Actions section since it's now in the header

print '</div>'; # Close pm2-container

&ui_print_footer("", "Return to module index");
