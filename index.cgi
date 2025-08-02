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
/* PM2 Module Specific Styles - Strictly scoped to prevent conflicts with other Webmin modules */
.pm2-container {
    max-width: 100%;
    margin: 0 auto;
    padding: 0 20px;
    position: relative;
    z-index: 1;
    isolation: isolate; /* Create new stacking context */
}

/* Prevent PM2 styles from leaking to other Webmin pages - All selectors must start with .pm2-container */
.pm2-container * {
    box-sizing: border-box;
}

/* Stats grid - ONLY inside PM2 container */
.pm2-container .stats-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
    gap: 16px;
    margin: 20px 0;
}

.stat-card {
    background: #2c3e50;
    border: 2px solid #34495e;
    border-radius: 8px;
    padding: 20px;
    text-align: center;
    color: #ecf0f1;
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
    border-color: #27ae60;
}
.stat-card.stopped { 
    border-color: #c0392b;
}
.stat-card.cpu { 
    border-color: #2980b9;
}
.stat-card.memory { 
    border-color: #8e44ad;
}
.stat-card.restarts {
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
    padding: 8px;
    max-height: 400px;
    overflow-y: auto;
    font-family: 'Courier New', monospace;
    font-size: 12px;
    line-height: 1.3;
    color: #f8f8f2;
    white-space: pre-wrap;
    background: #2d2d2d;
}

.log-panel-content pre {
    margin: 0;
    padding: 4px;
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
    background: #2c3e50 !important;
}

.pm2-container table tbody tr:hover td {
    background: #2c3e50;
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

.stream-scroll-indicator {
    position: absolute !important;
    bottom: 20px !important;
    right: 20px !important;
    background: rgba(68, 71, 90, 0.95) !important;
    color: #f8f8f2 !important;
    padding: 8px 12px !important;
    border-radius: 6px !important;
    font-size: 11px !important;
    font-weight: normal !important;
    z-index: 1000 !important;
    animation: fadeIn 0.3s ease !important;
    border: 1px solid #6272a4 !important;
    cursor: pointer !important;
    transition: all 0.2s ease !important;
}

.stream-scroll-indicator:hover {
    background: rgba(98, 114, 164, 0.95) !important;
    transform: translateY(-1px) !important;
}

.stream-scroll-status {
    color: #50fa7b !important;
    font-weight: bold !important;
    transition: color 0.3s ease !important;
}

/* Pulse animation for live indicators */
.live-pulse {
    animation: pulse 2s infinite;
}

.live-pulse-red {
    animation: pulse 2s infinite;
    font-size: 8px;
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

/* Enhanced streaming interface styles */
.stream-header {
    background: linear-gradient(135deg, #1e1e1e 0%, #2d2d2d 100%);
    border-bottom: 1px solid #44475a;
    padding: 12px 16px;
    display: grid;
    grid-template-columns: 1fr auto auto;
    gap: 16px;
    align-items: center;
    font-family: 'Courier New', monospace;
    font-size: 12px;
    border-radius: 8px 8px 0 0;
}

.stream-status {
    display: flex;
    align-items: center;
    gap: 8px;
    color: #f8f8f2;
}

.stream-indicator {
    font-size: 16px;
    text-shadow: 0 0 8px currentColor;
}

.streaming-pulse {
    animation: streamPulse 1s ease-in-out infinite;
}

@keyframes streamPulse {
    0%, 100% { opacity: 1; transform: scale(1); }
    50% { opacity: 0.6; transform: scale(1.1); }
}

.stream-text {
    font-weight: bold;
    color: #00ff41;
    text-transform: uppercase;
    letter-spacing: 1px;
}

.stream-time {
    color: #8be9fd;
    font-family: monospace;
}

.stream-rate {
    color: #6272a4;
    font-size: 10px;
}

.stream-stats {
    display: flex;
    gap: 12px;
    color: #6272a4;
    font-size: 10px;
}

.stream-stat {
    background: rgba(0, 255, 65, 0.1);
    padding: 2px 6px;
    border-radius: 3px;
    border: 1px solid rgba(0, 255, 65, 0.3);
}

.stream-controls {
    display: flex;
    gap: 6px;
}

.stream-btn {
    background: #44475a;
    color: #f8f8f2;
    border: none;
    padding: 4px 8px;
    border-radius: 4px;
    font-size: 10px;
    cursor: pointer;
    transition: all 0.2s ease;
    font-family: monospace;
    min-width: 60px;
}

.stream-btn:hover {
    transform: translateY(-1px);
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.3);
}

.stream-btn-success {
    background: #50fa7b;
    color: #282a36;
}

.stream-btn-success:hover {
    background: #5af78e;
}

.stream-btn-warning {
    background: #f1fa8c;
    color: #282a36;
}

.stream-btn-warning:hover {
    background: #f4fc95;
}

.stream-btn-danger {
    background: #ff5555;
    color: white;
}

.stream-btn-danger:hover {
    background: #ff6b6b;
}

.stream-btn-secondary {
    background: #6272a4;
    color: white;
}

.stream-btn-secondary:hover {
    background: #7285b7;
}

.log-terminal {
    background: #282a36;
    color: #f8f8f2;
    font-family: 'Fira Code', 'Monaco', 'Consolas', 'Courier New', monospace;
    font-size: 12px;
    line-height: 1.4;
    padding: 16px;
    height: 400px;
    overflow-y: auto;
    white-space: pre-wrap;
    word-wrap: break-word;
    border-radius: 0 0 8px 8px;
    position: relative;
    box-shadow: inset 0 0 20px rgba(0, 0, 0, 0.3);
}

.log-terminal::-webkit-scrollbar {
    width: 8px;
}

.log-terminal::-webkit-scrollbar-track {
    background: #44475a;
    border-radius: 4px;
}

.log-terminal::-webkit-scrollbar-thumb {
    background: #6272a4;
    border-radius: 4px;
}

.log-terminal::-webkit-scrollbar-thumb:hover {
    background: #7285b7;
}

/* Log syntax highlighting */
.log-timestamp {
    color: #8be9fd;
    font-weight: bold;
}

.log-error {
    color: #ff5555;
    font-weight: bold;
    background: rgba(255, 85, 85, 0.1);
    padding: 0 2px;
    border-radius: 2px;
}

.log-warning {
    color: #f1fa8c;
    font-weight: bold;
    background: rgba(241, 250, 140, 0.1);
    padding: 0 2px;
    border-radius: 2px;
}

.log-info {
    color: #50fa7b;
    font-weight: bold;
}

.log-debug {
    color: #6272a4;
    font-style: italic;
}

.log-status-200, .log-status-201, .log-status-204 {
    color: #50fa7b;
    background: rgba(80, 250, 123, 0.1);
    padding: 0 2px;
    border-radius: 2px;
}

.log-status-300, .log-status-301, .log-status-302, .log-status-304 {
    color: #f1fa8c;
    background: rgba(241, 250, 140, 0.1);
    padding: 0 2px;
    border-radius: 2px;
}

.log-status-400, .log-status-401, .log-status-403, .log-status-404 {
    color: #ffb86c;
    background: rgba(255, 184, 108, 0.1);
    padding: 0 2px;
    border-radius: 2px;
}

.log-status-500, .log-status-502, .log-status-503, .log-status-504 {
    color: #ff5555;
    background: rgba(255, 85, 85, 0.1);
    padding: 0 2px;
    border-radius: 2px;
}

.log-ip {
    color: #bd93f9;
    background: rgba(189, 147, 249, 0.1);
    padding: 0 2px;
    border-radius: 2px;
}

.log-url {
    color: #8be9fd;
    text-decoration: underline;
}

.log-json {
    color: #ff79c6;
    background: rgba(255, 121, 198, 0.1);
    padding: 0 2px;
    border-radius: 2px;
}

.log-path {
    color: #ffb86c;
}

.log-cleared {
    color: #6272a4;
    text-align: center;
    padding: 16px 20px 0 20px;
    margin-top: 8px;
    margin-bottom: 0;
    font-style: italic;
    background: rgba(98, 114, 164, 0.05);
    border-radius: 4px;
    border: 1px dashed #6272a4;
}

.stream-error {
    display: flex;
    align-items: center;
    gap: 16px;
    padding: 12px 20px 0 20px;
    margin-top: 8px;
    margin-bottom: 0;
    background: rgba(255, 85, 85, 0.1);
    border: 1px solid #ff5555;
    border-radius: 4px;
    color: #ff5555;
}

.error-icon {
    font-size: 24px;
    color: #ff5555;
}

.error-message strong {
    color: #ff5555;
    font-size: 14px;
}

.error-message small {
    color: #6272a4;
}

/* Improved log panel styling */
.log-panel {
    background: #1e1e1e;
    border-radius: 8px;
    margin: 16px 0;
    overflow: hidden;
    max-height: 0;
    opacity: 0;
    transition: all 0.4s ease-in-out;
    box-shadow: 0 8px 32px rgba(0, 0, 0, 0.3);
    border: 1px solid #44475a;
}

.log-panel.active {
    max-height: 600px;
    opacity: 1;
    border: 1px solid #44475a;
    box-shadow: 0 8px 32px rgba(0, 0, 0, 0.3);
}

.log-panel-header {
    background: linear-gradient(135deg, #44475a 0%, #6272a4 100%);
    padding: 12px 16px;
    display: flex;
    justify-content: space-between;
    align-items: center;
    border-bottom: 1px solid #6272a4;
}

.log-panel-title {
    color: #f8f8f2;
    font-weight: bold;
    margin: 0;
    font-family: 'Courier New', monospace;
    text-shadow: 0 1px 2px rgba(0, 0, 0, 0.5);
}

.log-panel-close {
    background: #ff5555;
    color: white;
    border: none;
    padding: 6px 12px;
    border-radius: 4px;
    cursor: pointer;
    font-size: 12px;
    font-weight: bold;
    transition: all 0.2s ease;
}

.log-panel-close:hover {
    background: #ff6b6b;
    transform: translateY(-1px);
    box-shadow: 0 2px 8px rgba(255, 85, 85, 0.3);
}
</style>

<script>
// Prevent script from running multiple times in Webmin AJAX context
if (typeof window.pm2DashboardInitialized !== 'undefined') {
    // Clean up existing intervals and variables
    if (window.autoRefreshInterval) {
        clearInterval(window.autoRefreshInterval);
        window.autoRefreshInterval = null;
    }
    if (window.rawStatusInterval) {
        clearInterval(window.rawStatusInterval);
        window.rawStatusInterval = null;
    }
    if (window.logStreamInterval) {
        clearInterval(window.logStreamInterval);
        window.logStreamInterval = null;
    }
    window.currentLogPanel = null;
}

// Mark as initialized
window.pm2DashboardInitialized = true;

try {
// Use global variables to prevent redeclaration errors
window.currentLogPanel = window.currentLogPanel || null;
window.autoRefreshInterval = window.autoRefreshInterval || null;
window.rawStatusInterval = window.rawStatusInterval || null;
window.logStreamInterval = window.logStreamInterval || null;
window.logStreamPaused = window.logStreamPaused || false;

// Start auto-refresh immediately when page loads
function initializePM2Dashboard() {
    // Only initialize if we're actually on the PM2 page
    if (!document.querySelector('.pm2-container')) {
        return;
    }
    
    // Clear any existing intervals to prevent conflicts
    if (window.autoRefreshInterval) {
        clearInterval(window.autoRefreshInterval);
        window.autoRefreshInterval = null;
    }
    if (window.rawStatusInterval) {
        clearInterval(window.rawStatusInterval);
        window.rawStatusInterval = null;
    }
    if (window.logStreamInterval) {
        clearInterval(window.logStreamInterval);
        window.logStreamInterval = null;
    }
    
    // Initialize with first data load
    setTimeout(() => {
        refreshProcessTable();
        refreshRawStatus();
    }, 1000);
    
    // Start intervals after initial load with more conservative timing
    setTimeout(() => {
        startAutoRefresh();
        startRawStatusRefresh();
    }, 2000);
}

// Run initialization on DOM ready and also immediately for Webmin AJAX context
document.addEventListener('DOMContentLoaded', initializePM2Dashboard);

// Also run immediately in case DOM is already loaded (common in Webmin AJAX)
if (document.readyState === 'loading') {
    // DOM is not ready yet
    document.addEventListener('DOMContentLoaded', initializePM2Dashboard);
} else {
    // DOM is already ready, run immediately
    setTimeout(initializePM2Dashboard, 100);
}

// Clean up when leaving the page
window.addEventListener('beforeunload', function() {
    cleanupPM2Dashboard();
});

// Also clean up on visibility change (when switching tabs/modules)
document.addEventListener('visibilitychange', function() {
    if (document.hidden) {
        cleanupPM2Dashboard();
    } else if (!document.hidden && document.querySelector('.pm2-container')) {
        setTimeout(initializePM2Dashboard, 500);
    }
});

function cleanupPM2Dashboard() {
    if (window.autoRefreshInterval) {
        clearInterval(window.autoRefreshInterval);
        window.autoRefreshInterval = null;
    }
    if (window.rawStatusInterval) {
        clearInterval(window.rawStatusInterval);
        window.rawStatusInterval = null;
    }
    if (window.logStreamInterval) {
        clearInterval(window.logStreamInterval);
        window.logStreamInterval = null;
    }
    if (window.logEventSource) {
        window.logEventSource.close();
        window.logEventSource = null;
    }
}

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
    // Only start refresh if we're on the PM2 page
    if (!document.querySelector('.pm2-container')) {
        return;
    }
    
    // Clear existing interval to prevent multiple intervals
    if (window.autoRefreshInterval) {
        clearInterval(window.autoRefreshInterval);
    }
    
    // Refresh immediately when starting
    refreshProcessTable();
    refreshCards();
    
    // Refresh every 3 seconds for less aggressive updates
    window.autoRefreshInterval = setInterval(() => {
        // Double-check we're still on the PM2 page before refreshing
        if (document.querySelector('.pm2-container')) {
            refreshProcessTable();
            refreshCards();
        } else {
            // Clean up if we're no longer on the PM2 page
            clearInterval(window.autoRefreshInterval);
            window.autoRefreshInterval = null;
        }
    }, 3000);
}

function startRawStatusRefresh() {
    // Only start refresh if we're on the PM2 page
    if (!document.querySelector('.pm2-container')) {
        return;
    }
    
    // Clear existing interval to prevent multiple intervals
    if (window.rawStatusInterval) {
        clearInterval(window.rawStatusInterval);
    }
    // Refresh raw status every 5 seconds
    window.rawStatusInterval = setInterval(() => {
        // Double-check we're still on the PM2 page before refreshing
        if (document.querySelector('.pm2-container')) {
            refreshRawStatus();
        } else {
            // Clean up if we're no longer on the PM2 page
            clearInterval(window.rawStatusInterval);
            window.rawStatusInterval = null;
        }
    }, 5000);
}

function refreshProcessTable() {
    // Only refresh if we're on the PM2 page
    if (!document.querySelector('.pm2-container')) {
        return;
    }
    
    // Create AbortController for this request
    if (window.pm2FetchController) {
        window.pm2FetchController.abort();
    }
    window.pm2FetchController = new AbortController();
    
    // Use the dedicated API endpoint for faster updates
    let apiUrl;
    if (window.location.pathname.includes('/pm2/')) {
        // Already in the pm2 module path
        apiUrl = window.location.pathname.replace(/\/[^\/]*$/, '/api-stats.cgi');
    } else {
        // Need to construct the full path
        apiUrl = window.location.origin + window.location.pathname.replace(/\/[^\/]*$/, '') + '/pm2/api-stats.cgi';
    }
    
    fetch(apiUrl, { 
        signal: window.pm2FetchController.signal,
        timeout: 5000 // 5 second timeout
    })
        .then(response => {
            if (!response.ok) {
                throw new Error('HTTP ' + response.status);
            }
            return response.json();
        })
        .then(data => {
            // Double-check we're still on PM2 page before updating
            if (!document.querySelector('.pm2-container')) {
                return;
            }
            
            // Update stats cards
            updateStatsCards(data.stats);
            
            // Update process table
            updateProcessTable(data.processes);
            
            // Update timestamp indicator
            updateTimestamp();
        })
        .catch(error => {
            // Only fallback if not aborted and still on PM2 page
            if (error.name !== 'AbortError' && document.querySelector('.pm2-container')) {
                fallbackRefresh();
            }
        })
        .finally(() => {
            // Clear the controller reference
            window.pm2FetchController = null;
        });
}

function refreshCards() {
    // Only refresh if we're on the PM2 page
    if (!document.querySelector('.pm2-container')) {
        return;
    }
    
    // Create AbortController for this request
    if (window.pm2CardsFetchController) {
        window.pm2CardsFetchController.abort();
    }
    window.pm2CardsFetchController = new AbortController();
    
    // Use the dedicated API endpoint for faster updates
    let apiUrl;
    if (window.location.pathname.includes('/pm2/')) {
        // Already in the pm2 module path
        apiUrl = window.location.pathname.replace(/\/[^\/]*$/, '/api-stats.cgi');
    } else {
        // Need to construct the full path
        apiUrl = window.location.origin + window.location.pathname.replace(/\/[^\/]*$/, '') + '/pm2/api-stats.cgi';
    }
    
    fetch(apiUrl, { 
        signal: window.pm2CardsFetchController.signal,
        timeout: 5000 // 5 second timeout
    })
        .then(response => {
            if (!response.ok) {
                throw new Error('Network response was not ok');
            }
            return response.json();
        })
        .then(data => {
            if (data && data.stats) {
                updateStatsCards(data.stats);
            }
            updateTimestamp();
        })
        .catch(error => {
            // Silently ignore fetch errors for cards refresh
        })
        .finally(() => {
            window.pm2CardsFetchController = null;
        });
}

function updateStatsCards(stats) {
    // Only update if we're on the PM2 page
    if (!document.querySelector('.pm2-container')) {
        return;
    }
    
    const statsGrid = document.querySelector('.pm2-container .stats-grid');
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
    // Try multiple selectors to find the table
    let table = document.querySelector('#tableView table tbody');
    if (!table) {
        table = document.querySelector('table tbody');
    }
    if (!table) {
        table = document.querySelector('.pm2-container table tbody');
    }
    
    if (!table) {
        return;
    }
    
    if (!processes || processes.length === 0) {
        table.innerHTML = '<tr><td colspan="8" style="text-align: center; color: #888;">No processes found</td></tr>';
        return;
    }
    
    table.innerHTML = '';
    
    processes.forEach((proc, index) => {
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
        
        // Actions - show different buttons based on status
        let actions = '<div class="pm2-actions">';
        if (proc.status === 'online') {
            // Process is running - show stop, restart, reload, delete, logs
            actions += `<button class="pm2-btn btn-warning" onclick="performAction('stop', '${proc.id}', '${proc.name}')">Stop</button>`;
            actions += `<button class="pm2-btn btn-success" onclick="performAction('restart', '${proc.id}', '${proc.name}')">Restart</button>`;
            actions += `<button class="pm2-btn btn-primary" onclick="performAction('reload', '${proc.id}', '${proc.name}')">Reload</button>`;
        } else {
            // Process is stopped - show start, delete, logs
            actions += `<button class="pm2-btn btn-success" onclick="performAction('start', '${proc.id}', '${proc.name}')">Start</button>`;
        }
        // Always show delete and logs
        actions += `<button class="pm2-btn btn-danger" onclick="performAction('delete', '${proc.id}', '${proc.name}')">Delete</button>`;
        actions += `<button class="pm2-btn btn-info" onclick="showLogs('${proc.id}', '${proc.name}')">Logs</button>`;
        actions += '</div>';
        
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
    // Find live indicators by class instead of invalid CSS selector
    const liveIndicators = document.querySelectorAll('.live-pulse');
    // Flash the live indicators to show update
    liveIndicators.forEach(indicator => {
        indicator.style.opacity = '0.5';
        setTimeout(() => {
            indicator.style.opacity = '1';
        }, 200);
    });
}

function fallbackRefresh() {
    // Only do fallback refresh if we're on the PM2 page
    if (!document.querySelector('.pm2-container')) {
        return;
    }
    
    // Fallback to full page refresh if API fails
    fetch(window.location.href)
        .then(response => response.text())
        .then(data => {
            const parser = new DOMParser();
            const doc = parser.parseFromString(data, 'text/html');
            
            // Update the stats cards - use scoped selector
            const newStats = doc.querySelector('.pm2-container .stats-grid');
            const currentStats = document.querySelector('.pm2-container .stats-grid');
            if (newStats && currentStats) {
                currentStats.innerHTML = newStats.innerHTML;
            }
            
            // Update the table in table view - use scoped selector
            const newTable = doc.querySelector('.pm2-container #tableView table');
            const currentTable = document.querySelector('.pm2-container #tableView table');
            if (newTable && currentTable) {
                currentTable.innerHTML = newTable.innerHTML;
            }
        })
        .catch(error => {
            // Fallback refresh failed - silently ignore
        });
}

function refreshRawStatus() {
    // Only refresh if we're on the PM2 page
    if (!document.querySelector('.pm2-container')) {
        return;
    }
    
    let apiUrl;
    if (window.location.pathname.includes('/pm2/')) {
        // Already in the pm2 module path
        apiUrl = window.location.pathname.replace(/\/[^\/]*$/, '/api-status.cgi');
    } else {
        // Need to construct the full path
        apiUrl = window.location.origin + window.location.pathname.replace(/\/[^\/]*$/, '') + '/pm2/api-status.cgi';
    }
    
    fetch(apiUrl)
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
            // Error refreshing raw status - show in UI only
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
    if (window.currentLogPanel) {
        const titleElement = window.currentLogPanel.querySelector('.log-panel-title');
        const contentElement = window.currentLogPanel.querySelector('.log-panel-content');
        
        if (titleElement && contentElement) {
            titleElement.textContent = title;
            contentElement.innerHTML = '<div class="log-loading">Loading...</div>';
        }
    } else {
        showLogPanel(title, '', true);
    }
    
    // Use the correct relative path
    let actionUrl;
    if (window.location.pathname.includes('/pm2/')) {
        // Already in the pm2 module path
        actionUrl = window.location.pathname.replace(/\/[^\/]*$/, '/action.cgi');
    } else {
        // Need to construct the full path
        actionUrl = window.location.origin + window.location.pathname.replace(/\/[^\/]*$/, '') + '/pm2/action.cgi';
    }
    const url = actionUrl + '?action=' + encodeURIComponent(action) + '&id=' + encodeURIComponent(id);
    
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
            
            const content = window.currentLogPanel ? window.currentLogPanel.querySelector('.log-panel-content') : null;
            if (content) {
                content.innerHTML = '<pre>' + result + '</pre>';
            }
            
            // Show success notification
            showGrowl('Action "' + action + '" completed successfully!');
            
            // Force immediate and aggressive refresh with multiple attempts
            setTimeout(() => {
                refreshProcessTable();
            }, 200);
            setTimeout(() => {
                refreshProcessTable();
            }, 800);
            setTimeout(() => {
                refreshProcessTable();
            }, 2000);
            setTimeout(() => {
                refreshProcessTable();
            }, 4000);
        })
        .catch(error => {
            // Action error - show in UI only
            const content = window.currentLogPanel ? window.currentLogPanel.querySelector('.log-panel-content') : null;
            if (content) {
                content.innerHTML = '<div style="color: #dc3545;">Failed to perform action: ' + error.message + '</div>';
            }
            showGrowl('Action failed: ' + error.message, 'error');
        });
}

function showLogs(id, name) {
    const title = name === 'all' ? 'All Process Logs' : 'Logs: ' + name + ' (ID: ' + id + ')';
    
    // If panel exists, update it; otherwise create it
    if (window.currentLogPanel) {
        const titleElement = window.currentLogPanel.querySelector('.log-panel-title');
        const contentElement = window.currentLogPanel.querySelector('.log-panel-content');
        
        if (titleElement && contentElement) {
            titleElement.textContent = title;
            contentElement.innerHTML = '<div class="log-loading">Loading live logs...</div>';
        }
    } else {
        showLogPanel(title, '', true, id === 'all');
    }
    
    // Start live log streaming
    startLogStream(id, name);
}

function startLogStream(id, name) {
    // Clear any existing log stream
    if (window.logStreamInterval) {
        clearInterval(window.logStreamInterval);
        window.logStreamInterval = null;
    }
    if (window.logEventSource) {
        window.logEventSource.close();
        window.logEventSource = null;
    }
    
    // Reset pause state for new stream
    window.logStreamPaused = false;
    window.logBuffer = []; // Buffer for streaming logs
    window.logStreamStats = {
        totalLines: 0,
        updateCount: 0,
        startTime: Date.now(),
        lastOffset: 0
    };
    
    // Function to highlight log content with syntax coloring
    function highlightLogs(logText) {
        if (!logText) return logText;
        
        return logText
            // Timestamps
            .replace(/(\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}\.\d{3}Z|\d{2}:\d{2}:\d{2})/g, '<span class="log-timestamp">$1</span>')
            // Error levels
            .replace(/\b(ERROR|FATAL|CRITICAL)\b/gi, '<span class="log-error">$1</span>')
            .replace(/\b(WARN|WARNING)\b/gi, '<span class="log-warning">$1</span>')
            .replace(/\b(INFO|INFORMATION)\b/gi, '<span class="log-info">$1</span>')
            .replace(/\b(DEBUG|TRACE)\b/gi, '<span class="log-debug">$1</span>')
            // HTTP status codes
            .replace(/\b([1-5]\d{2})\b/g, '<span class="log-status-$1">$1</span>')
            // IP addresses
            .replace(/\b(\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3})\b/g, '<span class="log-ip">$1</span>')
            // URLs
            .replace(/(https?:\/\/[^\s]+)/g, '<span class="log-url">$1</span>')
            // JSON-like objects (basic)
            .replace(/(\{[^}]*\})/g, '<span class="log-json">$1</span>')
            // File paths
            .replace(/([\/\\][\w\/\\.-]+\.[a-zA-Z0-9]+)/g, '<span class="log-path">$1</span>');
    }
    
    // Create the streaming interface
    const content = window.currentLogPanel ? window.currentLogPanel.querySelector('.log-panel-content') : null;
    if (!content) return;
    
    content.innerHTML = `
        <div class="stream-header">
            <div class="stream-status">
                <span class="stream-indicator streaming-pulse" style="color: #00ff41;">●</span>
                <span class="stream-text">CONNECTING</span>
                <span class="stream-time">Initializing...</span>
                <span class="stream-rate">output logs only</span>
            </div>
            <div class="stream-stats">
                <span class="stream-stat">Lines: 0</span>
                <span class="stream-stat">Uptime: 0s</span>
                <span class="stream-stat stream-scroll-status">Auto-scroll: ON</span>
            </div>
            <div class="stream-controls">
                <button onclick="pauseLogStream()" class="stream-btn stream-btn-warning">⏸ Pause</button>
                <button onclick="scrollToBottom()" class="stream-btn stream-btn-info">⬇ Bottom</button>
                <button onclick="clearLogBuffer()" class="stream-btn stream-btn-secondary">🗑 Clear</button>
                <button onclick="stopLogStream()" class="stream-btn stream-btn-danger">⏹ Stop</button>
            </div>
        </div>
        <div class="log-terminal" id="logContent">Connecting to real-time log stream...</div>
    `;
    
    // Use real EventSource streaming instead of polling
    let streamUrl;
    if (window.location.pathname.includes('/pm2/')) {
        streamUrl = window.location.pathname.replace(/\/[^\/]*$/, '/simple-logs.cgi');
    } else {
        streamUrl = window.location.origin + window.location.pathname.replace(/\/[^\/]*$/, '') + '/pm2/simple-logs.cgi';
    }

    let logContent = content.querySelector('#logContent');
    let logBuffer = '';
    let isInitialLoad = true;
    let liveStreamingStarted = false;
    
    // Update status
    const statusElements = content.querySelectorAll('.stream-text, .stream-time');
    if (statusElements.length >= 2) {
        statusElements[0].textContent = 'CONNECTING';
        statusElements[1].textContent = new Date().toLocaleTimeString();
    }

    if (logContent) {
        logContent.innerHTML = '<div class="log-cleared">Connecting to real-time log stream...</div>';
    }
    
    // Start true streaming with EventSource
    const streamingUrl = streamUrl + '?id=' + encodeURIComponent(id) + '&name=' + encodeURIComponent(name) + '&streaming=true';
    
    // Close any existing connection
    if (window.logEventSource) {
        window.logEventSource.close();
        window.logEventSource = null;
    }
    
    window.logEventSource = new EventSource(streamingUrl);
    
    // Add connection timeout safeguard
    const connectionTimeout = setTimeout(() => {
        if (window.logEventSource && window.logEventSource.readyState === EventSource.CONNECTING) {
            window.logEventSource.close();
            if (logContent) {
                logContent.innerHTML += '<div class="stream-error">--- Connection timeout, retrying... ---</div>';
            }
        }
    }, 30000); // 30 second timeout
    
    window.logEventSource.onopen = function(event) {
        // Clear timeout when connection opens
        clearTimeout(connectionTimeout);
        
        // Verify we're still on the PM2 page
        if (!document.querySelector('.pm2-container')) {
            window.logEventSource.close();
            return;
        }
    };
    
    window.logEventSource.onmessage = function(event) {
        // Verify we're still on the PM2 page before processing messages
        if (!document.querySelector('.pm2-container') || !window.currentLogPanel) {
            window.logEventSource.close();
            return;
        }
        
        const line = event.data;
        
        // Check for special messages
        if (line === '=== REAL-TIME LOG STREAM CONNECTED ===') {
            if (logContent) {
                logContent.innerHTML = '<div class="log-cleared">Connected to real-time stream - loading recent entries...</div>';
            }
            isInitialLoad = true;
            liveStreamingStarted = false;
            
            // Update status
            const statusElements = content.querySelectorAll('.stream-text, .stream-time');
            if (statusElements.length >= 2) {
                statusElements[0].textContent = 'CONNECTED';
                statusElements[1].textContent = new Date().toLocaleTimeString();
            }
            return;
        }
        
        if (line === '=== NOW STREAMING LIVE ===') {
            if (logContent) {
                const currentContent = logContent.textContent || '';
                logContent.innerHTML = highlightLogs(currentContent + '\n--- NOW STREAMING LIVE ---\n');
                logContent.scrollTop = logContent.scrollHeight;
            }
            isInitialLoad = false;
            liveStreamingStarted = true;
            
            // Update status
            const statusElements = content.querySelectorAll('.stream-text, .stream-time');
            if (statusElements.length >= 2) {
                statusElements[0].textContent = 'STREAMING';
                statusElements[1].textContent = new Date().toLocaleTimeString();
            }
            return;
        }
        
        if (!window.logStreamPaused && logContent) {
            if (isInitialLoad) {
                // For initial load, build up the buffer
                logBuffer += line + '\n';
                const highlightedContent = highlightLogs(logBuffer);
                logContent.innerHTML = highlightedContent;
                // Only auto-scroll during initial load
                logContent.scrollTop = logContent.scrollHeight;
            } else if (liveStreamingStarted) {
                // For live streaming, detect scroll position BEFORE any DOM changes
                const scrollHeight = logContent.scrollHeight;
                const scrollTop = logContent.scrollTop;
                const clientHeight = logContent.clientHeight;
                const wasAtBottom = (scrollTop >= (scrollHeight - clientHeight - 50));
                
                // Create a text node for the new line (no HTML parsing needed for simple append)
                const newLineText = line + '\n';
                
                // Get current content as text to manage line count
                const existingContent = logContent.textContent || '';
                const newContent = existingContent + newLineText;
                
                // Keep only the last 1000 lines to prevent memory issues
                const lines = newContent.split('\n');
                if (lines.length > 1000) {
                    // Need to trim - this requires innerHTML update
                    const trimmedContent = lines.slice(-1000).join('\n');
                    const highlightedContent = highlightLogs(trimmedContent);
                    logContent.innerHTML = highlightedContent;
                    
                    // Only auto-scroll if user was at bottom before the update
                    if (wasAtBottom) {
                        logContent.scrollTop = logContent.scrollHeight;
                    }
                } else {
                    // Just append the new line without touching existing content
                    const textNode = document.createTextNode(newLineText);
                    logContent.appendChild(textNode);
                    
                    // Only auto-scroll if user was at bottom before adding content
                    if (wasAtBottom) {
                        logContent.scrollTop = logContent.scrollHeight;
                    }
                }
                
                // Update scroll status indicator
                const scrollStatus = document.querySelector('.stream-scroll-status');
                if (scrollStatus) {
                    const currentScrollTop = logContent.scrollTop;
                    const currentScrollHeight = logContent.scrollHeight;
                    const currentClientHeight = logContent.clientHeight;
                    const isCurrentlyAtBottom = (currentScrollTop >= (currentScrollHeight - currentClientHeight - 50));
                    
                    if (isCurrentlyAtBottom) {
                        scrollStatus.textContent = 'Auto-scroll: ON';
                        scrollStatus.style.color = '#50fa7b';
                    } else {
                        scrollStatus.textContent = 'Auto-scroll: OFF';
                        scrollStatus.style.color = '#f1fa8c';
                    }
                }
                
                // Update stats
                window.logStreamStats.totalLines = (newContent.match(/\n/g) || []).length;
                window.logStreamStats.updateCount++;
                
                // Update UI stats periodically
                if (window.logStreamStats.updateCount % 10 === 0) {
                    const timestamp = new Date().toLocaleTimeString();
                    const uptime = Math.round((Date.now() - window.logStreamStats.startTime) / 1000);
                    
                    const statsElements = content.querySelectorAll('.stream-stat');
                    if (statsElements.length >= 3) {
                        statsElements[0].textContent = `Lines: ${window.logStreamStats.totalLines}`;
                        statsElements[1].textContent = `Uptime: ${uptime}s`;
                    }
                    
                    const timeElement = content.querySelector('.stream-time');
                    if (timeElement) {
                        timeElement.textContent = timestamp;
                    }
                }
            }
        }
    };
    
    window.logEventSource.onerror = function(event) {
        // Clear connection timeout since we got an event
        clearTimeout(connectionTimeout);
        
        // Verify we're still on the PM2 page
        if (!document.querySelector('.pm2-container') || !window.currentLogPanel) {
            if (window.logEventSource) {
                window.logEventSource.close();
                window.logEventSource = null;
            }
            return;
        }
        
        if (window.logEventSource.readyState === EventSource.CLOSED) {
            if (logContent) {
                logContent.innerHTML += '<div class="stream-error">--- Connection closed ---</div>';
            }
            
            // Update status
            const statusElements = content.querySelectorAll('.stream-text, .stream-time');
            if (statusElements.length >= 2) {
                statusElements[0].textContent = 'DISCONNECTED';
                statusElements[1].textContent = new Date().toLocaleTimeString();
            }
        } else {
            if (logContent) {
                logContent.innerHTML += '<div class="stream-error">--- Connection error, retrying... ---</div>';
            }
            
            // Update status
            const statusElements = content.querySelectorAll('.stream-text, .stream-time');
            if (statusElements.length >= 2) {
                statusElements[0].textContent = 'RECONNECTING';
                statusElements[1].textContent = new Date().toLocaleTimeString();
            }
        }
    };
    
    // Add scroll event listener for pause/resume
    if (logContent) {
        logContent.addEventListener('scroll', handleLogScroll);
    }
}

function stopLogStream() {
    // Close EventSource connection
    if (window.logEventSource) {
        window.logEventSource.close();
        window.logEventSource = null;
    }
    window.logStreamPaused = false;
    showGrowl('Log stream stopped');
}

function pauseLogStream() {
    window.logStreamPaused = true;
    showGrowl('Log stream paused', 'info');
}

function resumeLogStream() {
    window.logStreamPaused = false;
    showGrowl('Log stream resumed', 'success');
    
    // Scroll to bottom when resuming
    const logContent = document.querySelector('#logContent');
    if (logContent) {
        logContent.scrollTop = logContent.scrollHeight;
    }
}

function scrollToBottom() {
    const logContent = document.querySelector('#logContent');
    if (logContent) {
        logContent.scrollTop = logContent.scrollHeight;
        
        // Update auto-scroll indicator
        const scrollStatus = document.querySelector('.stream-scroll-status');
        if (scrollStatus) {
            scrollStatus.textContent = 'Auto-scroll: ON';
            scrollStatus.style.color = '#50fa7b';
        }
        
        showGrowl('Scrolled to bottom - auto-scroll resumed', 'info');
    }
}

function clearLogBuffer() {
    const logContent = document.querySelector('#logContent');
    if (logContent) {
        logContent.innerHTML = '<div class="log-cleared">Log buffer cleared - waiting for new entries...</div>';
        showGrowl('Log buffer cleared');
    }
}

function handleLogScroll(event) {
    const logContent = event.target;
    const scrollHeight = logContent.scrollHeight;
    const scrollTop = logContent.scrollTop;
    const clientHeight = logContent.clientHeight;
    
    // Check if user is at the bottom (within 50px tolerance)
    const isAtBottom = scrollTop >= (scrollHeight - clientHeight - 50);
    
    // Update scroll status indicator in real-time
    const scrollStatus = document.querySelector('.stream-scroll-status');
    if (scrollStatus) {
        if (isAtBottom) {
            scrollStatus.textContent = 'Auto-scroll: ON';
            scrollStatus.style.color = '#50fa7b';
        } else {
            scrollStatus.textContent = 'Auto-scroll: OFF';
            scrollStatus.style.color = '#f1fa8c';
        }
    }
    
    // Remove any existing scroll indicator
    const existingIndicator = document.querySelector('.stream-scroll-indicator');
    if (existingIndicator) {
        existingIndicator.remove();
    }
    
    // Show subtle indicator only when user scrolls up from the bottom
    if (!isAtBottom && !window.logStreamPaused) {
        const indicator = document.createElement('div');
        indicator.className = 'stream-scroll-indicator';
        indicator.innerHTML = '⬇ Auto-scroll paused - scroll to bottom to resume';
        indicator.style.cssText = `
            position: absolute;
            bottom: 20px;
            right: 20px;
            background: rgba(68, 71, 90, 0.95);
            color: #f8f8f2;
            padding: 8px 12px;
            border-radius: 6px;
            font-size: 11px;
            font-weight: normal;
            z-index: 1000;
            animation: fadeIn 0.3s ease;
            border: 1px solid #6272a4;
            cursor: pointer;
        `;
        
        // Make it clickable to scroll to bottom
        indicator.onclick = function() {
            scrollToBottom();
            indicator.remove();
        };
        
        logContent.parentElement.style.position = 'relative';
        logContent.parentElement.appendChild(indicator);
        
        // Auto-hide after 4 seconds
        setTimeout(() => {
            if (indicator.parentElement) {
                indicator.remove();
            }
        }, 4000);
    }
}

function showLogPanel(title, content, isLoading, isAllLogs = false) {
    // Close existing panel if open
    if (window.currentLogPanel) {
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
    
    if (rawView && !rawView.classList.contains('hidden')) {
        insertAfter = rawView;
    } else if (tableView) {
        insertAfter = tableView;
    }
    
    if (insertAfter && insertAfter.parentNode) {
        insertAfter.parentNode.insertBefore(panel, insertAfter.nextSibling);
    }
    
    window.currentLogPanel = panel;
    
    // Animate open
    setTimeout(() => {
        panel.classList.add('active');
    }, 10);
}

function closeLogPanel() {
    // Stop log streaming when closing panel
    if (window.logStreamInterval) {
        clearInterval(window.logStreamInterval);
        window.logStreamInterval = null;
    }
    if (window.logEventSource) {
        window.logEventSource.close();
        window.logEventSource = null;
    }
    
    if (window.currentLogPanel) {
        window.currentLogPanel.classList.remove('active');
        setTimeout(() => {
            if (window.currentLogPanel && window.currentLogPanel.parentNode) {
                window.currentLogPanel.parentNode.removeChild(window.currentLogPanel);
            }
            window.currentLogPanel = null;
        }, 400);
    }
}

function switchToTableView() {
    const tableView = document.getElementById('tableView');
    const rawView = document.getElementById('rawStatusView');
    const tableBtn = document.getElementById('tableViewBtn');
    const rawBtn = document.getElementById('rawViewBtn');
    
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
        
    } else {
    }
}

function switchToRawView() {
    const tableView = document.getElementById('tableView');
    const rawView = document.getElementById('rawStatusView');
    const tableBtn = document.getElementById('tableViewBtn');
    const rawBtn = document.getElementById('rawViewBtn');
    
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
        
    } else {
    }
}

// Add missing toggleAutoRefresh function
window.toggleAutoRefresh = function() {
    if (window.autoRefreshInterval) {
        clearInterval(window.autoRefreshInterval);
        window.autoRefreshInterval = null;
        showGrowl('Auto-refresh stopped', 'info');
    } else {
        startAutoRefresh();
        showGrowl('Auto-refresh started', 'success');
    }
};

// Make all functions globally accessible to prevent "not defined" errors in Webmin
window.showGrowl = showGrowl;
window.startAutoRefresh = startAutoRefresh;
window.startRawStatusRefresh = startRawStatusRefresh;
window.refreshProcessTable = refreshProcessTable;
window.refreshRawStatus = refreshRawStatus;
window.performAction = performAction;
window.showLogs = showLogs;
window.startLogStream = startLogStream;
window.stopLogStream = stopLogStream;
window.pauseLogStream = pauseLogStream;
window.resumeLogStream = resumeLogStream;
window.handleLogScroll = handleLogScroll;
window.showLogPanel = showLogPanel;
window.closeLogPanel = closeLogPanel;
window.switchToTableView = switchToTableView;
window.switchToRawView = switchToRawView;
window.clearLogBuffer = clearLogBuffer;
window.scrollToBottom = scrollToBottom;

// Cleanup function to stop all updates and connections
function cleanupAllUpdates() {
    try {
        // Stop auto-refresh timer
        if (window.autoRefreshInterval) {
            clearInterval(window.autoRefreshInterval);
            window.autoRefreshInterval = null;
        }
        
        // Stop raw status refresh timer
        if (window.rawStatusInterval) {
            clearInterval(window.rawStatusInterval);
            window.rawStatusInterval = null;
        }
        
        // Stop log streaming interval (if any)
        if (window.logStreamInterval) {
            clearInterval(window.logStreamInterval);
            window.logStreamInterval = null;
        }
        
        // Close EventSource connection
        if (window.logEventSource) {
            try {
                window.logEventSource.close();
            } catch (e) {
                // Ignore errors when closing EventSource
            }
            window.logEventSource = null;
        }
        
        // Reset log streaming state
        window.logStreamPaused = false;
        window.logBuffer = null;
        window.logStreamStats = null;
        
        // Close any open log panels
        if (window.currentLogPanel) {
            try {
                closeLogPanel();
            } catch (e) {
                // Force cleanup if closeLogPanel fails
                if (window.currentLogPanel && window.currentLogPanel.parentNode) {
                    window.currentLogPanel.parentNode.removeChild(window.currentLogPanel);
                }
                window.currentLogPanel = null;
            }
        }
        
        // Clear any pending fetch requests by aborting them
        if (window.AbortController && window.pm2FetchController) {
            try {
                window.pm2FetchController.abort();
            } catch (e) {
                // Ignore abort errors
            }
            window.pm2FetchController = null;
        }
        
        // Clear any timeout/interval IDs that might be running
        for (let i = 1; i < 99999; i++) {
            try {
                clearTimeout(i);
                clearInterval(i);
            } catch (e) {
                // Some IDs might not exist, ignore errors
                break;
            }
        }
        
        // Force garbage collection hint
        if (window.gc && typeof window.gc === 'function') {
            try {
                window.gc();
            } catch (e) {
                // gc() not available in all browsers
            }
        }
        
        // Remove any PM2-specific event listeners
        const pm2Elements = document.querySelectorAll('.pm2-container *');
        pm2Elements.forEach(element => {
            if (element.removeEventListener) {
                try {
                    // Remove common event listeners
                    element.removeEventListener('click', handleLogScroll);
                    element.removeEventListener('scroll', handleLogScroll);
                } catch (e) {
                    // Ignore errors removing listeners
                }
            }
        });
        
    } catch (error) {
        // Cleanup should never fail completely
    }
}

// Add event listeners for page navigation and visibility changes
window.addEventListener('beforeunload', function(event) {
    cleanupAllUpdates();
});

window.addEventListener('unload', function(event) {
    cleanupAllUpdates();
});

// Handle window focus/blur events
window.addEventListener('blur', function(event) {
    // Window lost focus, pause streaming to save resources
    if (window.logEventSource) {
        window.logStreamPaused = true;
    }
});

window.addEventListener('focus', function(event) {
    // Window gained focus, resume if we're still on PM2 page
    if (document.querySelector('.pm2-container') && window.logEventSource) {
        window.logStreamPaused = false;
    }
});

// Handle page visibility change (tab switching, minimizing, etc.)
document.addEventListener('visibilitychange', function() {
    if (document.hidden) {
        // Page is hidden, stop updates to save resources
        cleanupAllUpdates();
    } else {
        // Page is visible again, restart auto-refresh if it was enabled
        // Only restart if we're still on the PM2 page
        if (document.querySelector('.pm2-container')) {
            // Small delay to ensure page is fully visible
            setTimeout(function() {
                initializePM2Dashboard();
            }, 100);
        }
    }
});

// Handle popstate (back/forward button navigation)
window.addEventListener('popstate', function(event) {
    cleanupAllUpdates();
});

// Enhanced navigation detection for Webmin
// Watch for URL changes (Webmin often uses AJAX navigation)
let currentUrl = window.location.href;
let urlCheckInterval = setInterval(function() {
    if (window.location.href !== currentUrl) {
        // URL changed, we're navigating away
        cleanupAllUpdates();
        currentUrl = window.location.href;
        
        // If we're no longer on PM2 page, stop the URL checking
        if (!window.location.href.includes('/pm2/') && !document.querySelector('.pm2-container')) {
            clearInterval(urlCheckInterval);
        }
    }
}, 1000);

// Handle Webmin module navigation (specific to Webmin's navigation system)
if (window.webmin_navigate && typeof window.webmin_navigate === 'function') {
    // Store original function on window object to avoid variable redeclaration
    if (!window.pm2OriginalWebminNavigate) {
        window.pm2OriginalWebminNavigate = window.webmin_navigate;
    }
    
    window.webmin_navigate = function() {
        cleanupAllUpdates();
        return window.pm2OriginalWebminNavigate.apply(this, arguments);
    };
}

// Handle hash changes (in case Webmin uses hash routing)
window.addEventListener('hashchange', function(event) {
    // Check if we're leaving PM2 context
    if (!window.location.hash.includes('pm2') && !document.querySelector('.pm2-container')) {
        cleanupAllUpdates();
    }
});

// Enhanced click detection for navigation
document.addEventListener('click', function(event) {
    const target = event.target;
    
    // Check if it's a navigation link that would leave the PM2 page
    if (target.tagName === 'A' && target.href) {
        const href = target.href.toLowerCase();
        const currentPath = window.location.pathname.toLowerCase();
        
        // Cleanup if navigating away from PM2 module
        if (currentPath.includes('/pm2/') && 
            (!href.includes('/pm2/') || 
             href.includes('index.cgi?module=') ||
             href.includes('/webmin/') ||
             href === '#' || 
             href.startsWith('javascript:'))) {
            cleanupAllUpdates();
        }
    }
    
    // Handle Webmin module buttons/links
    if (target.classList.contains('btn') || target.closest('.btn')) {
        const btn = target.classList.contains('btn') ? target : target.closest('.btn');
        if (btn.textContent && (
            btn.textContent.includes('Refresh') ||
            btn.textContent.includes('Back') ||
            btn.textContent.includes('Home') ||
            btn.href && !btn.href.includes('/pm2/')
        )) {
            setTimeout(cleanupAllUpdates, 100);
        }
    }
}, true); // Use capture to catch events early

// Monitor DOM changes to detect when PM2 content is removed
const observer = new MutationObserver(function(mutations) {
    mutations.forEach(function(mutation) {
        // Check if PM2 container was removed
        if (mutation.type === 'childList') {
            mutation.removedNodes.forEach(function(node) {
                if (node.nodeType === Node.ELEMENT_NODE && 
                    (node.classList.contains('pm2-container') || 
                     node.querySelector && node.querySelector('.pm2-container'))) {
                    cleanupAllUpdates();
                }
            });
        }
    });
});

// Start observing the document body for changes
if (document.body) {
    observer.observe(document.body, {
        childList: true,
        subtree: true
    });
}

// Periodic health check to ensure we cleanup if page context changes
let healthCheckInterval = setInterval(function() {
    // If we don't have a PM2 container but have active connections, cleanup
    if (!document.querySelector('.pm2-container') && 
        (window.logEventSource || window.autoRefreshInterval || window.rawStatusInterval)) {
        cleanupAllUpdates();
        // Stop health checks if we're not on PM2 page
        clearInterval(healthCheckInterval);
    }
}, 5000);

// Handle navigation within the same page (Webmin navigation)
// Override any existing navigation handlers to ensure cleanup - safer approach
if (window.navigate && typeof window.navigate === 'function') {
    // Store original function on window object to avoid variable redeclaration
    if (!window.pm2OriginalNavigate) {
        window.pm2OriginalNavigate = window.navigate;
    }
    
    window.navigate = function() {
        cleanupAllUpdates();
        return window.pm2OriginalNavigate.apply(this, arguments);
    };
}

// Also handle clicks on navigation links
document.addEventListener('click', function(event) {
    const target = event.target;
    // Check if it's a navigation link that would leave the PM2 page
    if (target.tagName === 'A' && target.href && 
        !target.href.includes('/pm2/') && 
        !target.href.includes('#')) {
        cleanupAllUpdates();
    }
});

} catch (error) {
    // Prevent JavaScript errors from breaking the page
    console.error('PM2 Dashboard script error:', error);
    // Ensure basic cleanup still works
    if (typeof cleanupAllUpdates === 'function') {
        try {
            cleanupAllUpdates();
        } catch (cleanupError) {
            console.error('Cleanup error:', cleanupError);
        }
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
        
        # Create action buttons with improved styling and JavaScript handlers - context-aware
        my $actions = '<div class="pm2-actions">';
        if ($status eq 'online') {
            # Process is running - show stop, restart, reload, delete, logs
            $actions .= '<button class="pm2-btn btn-warning" onclick="performAction(\'stop\', \'' . $pm_id . '\', \'' . $name . '\')">Stop</button>';
            $actions .= '<button class="pm2-btn btn-success" onclick="performAction(\'restart\', \'' . $pm_id . '\', \'' . $name . '\')">Restart</button>';
            $actions .= '<button class="pm2-btn btn-primary" onclick="performAction(\'reload\', \'' . $pm_id . '\', \'' . $name . '\')">Reload</button>';
        } else {
            # Process is stopped - show start, delete, logs
            $actions .= '<button class="pm2-btn btn-success" onclick="performAction(\'start\', \'' . $pm_id . '\', \'' . $name . '\')">Start</button>';
        }
        # Always show delete and logs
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
