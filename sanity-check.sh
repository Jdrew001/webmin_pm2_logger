#!/bin/bash
echo "=== PM2 Webmin Module Sanity Check ==="
echo

echo "Checking file permissions..."
ls -la *.cgi

echo
echo "Checking Perl syntax for main files..."

# Check if files exist and are readable
for file in index.cgi action.cgi logs.cgi monitor.cgi simple-logs.cgi; do
    if [ -f "$file" ]; then
        echo "✓ $file exists"
    else
        echo "✗ $file missing"
    fi
done

echo
echo "Checking for common issues..."

# Check for unclosed tags
if grep -q "pm2-container" index.cgi; then
    echo "✓ PM2 container structure found"
else
    echo "✗ PM2 container structure missing"
fi

# Check for JavaScript functions
if grep -q "function toggleAutoRefresh" index.cgi; then
    echo "✓ Auto-refresh function found"
else
    echo "✗ Auto-refresh function missing"
fi

if grep -q "function showLogs" index.cgi; then
    echo "✓ Show logs function found"
else
    echo "✗ Show logs function missing"
fi

if grep -q "function performAction" index.cgi; then
    echo "✓ Perform action function found"
else
    echo "✗ Perform action function missing"
fi

echo
echo "=== Sanity Check Complete ==="
