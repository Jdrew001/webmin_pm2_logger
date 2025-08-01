#!/bin/bash
# install-webmin-module.sh
# Installation script for PM2 Manager Webmin module

echo "PM2 Manager - Webmin Module Installation Script"
echo "=============================================="

# Check if running as root
if [ "$EUID" -ne 0 ]; then
    echo "Please run this script as root (use sudo)"
    exit 1
fi

# Find Webmin installation directory
WEBMIN_DIR=""
if [ -d "/usr/share/webmin" ]; then
    WEBMIN_DIR="/usr/share/webmin"
elif [ -d "/etc/webmin" ]; then
    WEBMIN_DIR="/etc/webmin"
elif [ -d "/opt/webmin" ]; then
    WEBMIN_DIR="/opt/webmin"
else
    echo "Webmin installation directory not found!"
    echo "Please specify the path manually:"
    read -p "Enter Webmin directory path: " WEBMIN_DIR
fi

echo "Using Webmin directory: $WEBMIN_DIR"

# Create module directory
MODULE_DIR="$WEBMIN_DIR/pm2-manager"
echo "Creating module directory: $MODULE_DIR"
mkdir -p "$MODULE_DIR"

# Copy files
echo "Copying module files..."
cp *.cgi "$MODULE_DIR/"
cp *.pl "$MODULE_DIR/"
cp config "$MODULE_DIR/"
cp module.info "$MODULE_DIR/"
cp README.md "$MODULE_DIR/"

# Set permissions
echo "Setting permissions..."
chmod +x "$MODULE_DIR"/*.cgi
chmod +x "$MODULE_DIR"/*.pl
chmod 644 "$MODULE_DIR"/config
chmod 644 "$MODULE_DIR"/module.info
chown -R root:root "$MODULE_DIR"

# Check if PM2 is installed
if ! command -v pm2 &> /dev/null; then
    echo "WARNING: PM2 is not installed or not in PATH"
    echo "Please install PM2: npm install -g pm2"
fi

echo ""
echo "Installation completed!"
echo ""
echo "Next steps:"
echo "1. Login to Webmin"
echo "2. Go to Webmin Configuration → Webmin Modules" 
echo "3. Click 'Refresh Modules' or restart Webmin"
echo "4. Look for 'PM2 Process Manager' under System category"
echo ""
echo "If the module doesn't appear, try:"
echo "- Restart Webmin service"
echo "- Check Webmin error logs"
echo "- Verify file permissions"
