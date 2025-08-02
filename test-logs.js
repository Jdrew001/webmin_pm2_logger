#!/usr/bin/env node

// Test script to generate log entries for testing live streaming
// Usage: node test-logs.js [process-name] [interval-ms]

const processName = process.argv[2] || 'log-test-app';
const interval = parseInt(process.argv[3]) || 2000;

console.log(`Starting log generator for process: ${processName}`);
console.log(`Log interval: ${interval}ms`);
console.log(`Use PM2 to manage this: pm2 start test-logs.js --name ${processName}`);
console.log('----');

let counter = 1;

const logMessages = [
    'API request received',
    'Database query executed',
    'Cache hit',
    'User authentication successful',
    'Email sent successfully',
    'File uploaded',
    'Processing background job',
    'External API called',
    'Memory usage check',
    'Health check passed'
];

function generateLog() {
    const timestamp = new Date().toISOString();
    const message = logMessages[Math.floor(Math.random() * logMessages.length)];
    const level = Math.random() > 0.8 ? 'ERROR' : Math.random() > 0.6 ? 'WARN' : 'INFO';
    
    console.log(`[${timestamp}] ${level}: ${message} (event #${counter})`);
    
    if (Math.random() > 0.9) {
        console.error(`[${timestamp}] ERROR: Simulated error for testing (event #${counter})`);
    }
    
    counter++;
}

// Generate initial log
generateLog();

// Generate logs at specified interval
setInterval(generateLog, interval);

// Handle graceful shutdown
process.on('SIGINT', () => {
    console.log('\nStopping log generator...');
    process.exit(0);
});

process.on('SIGTERM', () => {
    console.log('\nStopping log generator...');
    process.exit(0);
});
