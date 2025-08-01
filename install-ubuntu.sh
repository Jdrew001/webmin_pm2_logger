#!/bin/bash
# install-pm2-webmin.sh
# Installation script for PM2 Webmin module on Ubuntu

echo "🚀 Installing PM2 Webmin Module..."

# Find Webmin installation directory
WEBMIN_DIR=""
for dir in /usr/share/webmin /etc/webmin /opt/webmin; do
    if [ -d "$dir" ]; then
        WEBMIN_DIR="$dir"
        break
    fi
done

if [ -z "$WEBMIN_DIR" ]; then
    echo "❌ Error: Webmin installation directory not found!"
    echo "Please install Webmin first or specify the correct path."
    exit 1
fi

echo "📍 Found Webmin at: $WEBMIN_DIR"

# Create module directory
MODULE_DIR="$WEBMIN_DIR/pm2-manager"
echo "📁 Creating module directory: $MODULE_DIR"
sudo mkdir -p "$MODULE_DIR"

# Copy all files
echo "📋 Copying module files..."
sudo cp ./*.cgi "$MODULE_DIR/"
sudo cp ./*.pl "$MODULE_DIR/"
sudo cp ./module.info "$MODULE_DIR/"
sudo cp ./config "$MODULE_DIR/"
sudo cp ./README.md "$MODULE_DIR/" 2>/dev/null || true

# Set proper permissions
echo "🔐 Setting permissions..."
sudo chmod +x "$MODULE_DIR"/*.cgi
sudo chmod +x "$MODULE_DIR"/*.pl
sudo chmod 644 "$MODULE_DIR"/module.info
sudo chmod 644 "$MODULE_DIR"/config
sudo chown -R root:root "$MODULE_DIR"

# Check if PM2 is installed
if ! command -v pm2 &> /dev/null; then
    echo "⚠️  Warning: PM2 is not installed!"
    echo "Install PM2 with: npm install -g pm2"
else
    echo "✅ PM2 is installed: $(pm2 --version)"
fi

# Restart Webmin to recognize the new module
echo "🔄 Restarting Webmin..."
sudo systemctl restart webmin 2>/dev/null || sudo service webmin restart 2>/dev/null || echo "Please restart Webmin manually"

echo ""
echo "🎉 Installation Complete!"
echo ""
echo "📍 Your PM2 module should now be available at:"
echo "   Webmin → System → PM2 Process Manager"
echo ""
echo "🔧 If you don't see it:"
echo "   1. Go to Webmin Configuration → Webmin Modules"
echo "   2. Click 'Refresh Modules'"
echo "   3. Or manually install from: $MODULE_DIR"
echo ""
echo "📋 Requirements:"
echo "   - PM2 must be installed: npm install -g pm2"
echo "   - Webmin user must have access to PM2 commands"
echo ""
