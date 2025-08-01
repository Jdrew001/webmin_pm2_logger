# PM2 Manager for Webmin

A comprehensive PM2 process manager plugin for Webmin with advanced features including logs viewer, individual process controls, and real-time monitoring.

## Features

✅ **Process Overview**
- View all PM2 processes with detailed information
- Real-time CPU and memory usage
- Process status, uptime, and restart counts
- Beautiful tabular interface with color-coded status

✅ **Individual Process Controls**
- Restart specific processes
- Stop/Start individual apps
- Reload processes (zero-downtime for supported apps)
- Delete processes with confirmation
- One-click actions for each process

✅ **Advanced Logs Viewer**
- View logs for individual processes or all processes
- Configurable log line count (50, 100, 200, 500, 1000)
- Toggle between standard and error logs
- Auto-refresh functionality
- Syntax highlighting for timestamps and errors
- Real-time log monitoring

✅ **System Monitoring**
- Real-time dashboard with auto-refresh
- System-wide metrics and totals
- Process grid view with individual stats
- Memory and CPU usage visualization

✅ **Global Actions**
- Restart all processes
- Stop all processes  
- Reload all processes
- View combined logs from all processes

## Installation

### 1. Copy Files to Webmin Module Directory

```bash
# Create the module directory
sudo mkdir -p /usr/share/webmin/pm2-manager

# Copy all files to the module directory
sudo cp -r * /usr/share/webmin/pm2-manager/

# Set proper permissions
sudo chmod +x /usr/share/webmin/pm2-manager/*.cgi
sudo chmod +x /usr/share/webmin/pm2-manager/*.pl
sudo chown -R root:root /usr/share/webmin/pm2-manager/
```

### 2. Install the Module in Webmin

1. Login to your Webmin interface
2. Go to **Webmin Configuration** → **Webmin Modules**
3. Click **Install Module**
4. Select **From local file** and choose the module directory
5. Click **Install Module**

### 3. Prerequisites

Make sure PM2 is installed and accessible:

```bash
# Install PM2 globally
npm install -g pm2

# Verify PM2 is working
pm2 status

# Make sure PM2 commands work for the webmin user
sudo -u webmin pm2 status
```

## Usage

### Main Interface (`index.cgi`)
- Access via Webmin → System → PM2 Process Manager
- View all processes in a detailed table
- Use action buttons for individual process control
- Click "Logs" to view process logs
- Use global actions at the bottom

### Logs Viewer (`logs.cgi`)
- Click "Logs" button next to any process
- Configure number of lines to display
- Toggle between standard and error logs
- Use auto-refresh for real-time monitoring
- Individual process controls available

### System Monitor (`monitor.cgi`)
- Real-time dashboard with auto-refresh every 5 seconds
- System overview with totals and metrics
- Individual process cards with detailed stats
- Quick actions for each process

## File Structure

```
webmin_pm2_logger/
├── index.cgi          # Main process manager interface
├── action.cgi         # Handle individual process actions
├── logs.cgi           # Advanced logs viewer
├── monitor.cgi        # Real-time monitoring dashboard
├── restart.cgi        # Legacy restart all (for compatibility)
├── config             # Webmin module configuration
├── module_info.pl     # Module information
├── pm2-lib.pl         # Common PM2 functions library
└── README.md          # This file
```

## API Endpoints

### Actions (`action.cgi`)
- `?action=restart&id=<process_id>` - Restart specific process
- `?action=restart&id=all` - Restart all processes
- `?action=stop&id=<process_id>` - Stop specific process
- `?action=stop&id=all` - Stop all processes
- `?action=reload&id=<process_id>` - Reload specific process
- `?action=reload&id=all` - Reload all processes
- `?action=delete&id=<process_id>` - Delete specific process

### Logs (`logs.cgi`)
- `?id=<process_id>&name=<process_name>` - View logs for specific process
- `?id=all&name=all` - View logs for all processes
- `&lines=<number>` - Number of log lines (default: 100)
- `&error=1` - Show error logs only

## Troubleshooting

### PM2 Command Not Found
```bash
# Add PM2 to system PATH
echo 'export PATH=$PATH:/usr/local/bin' >> /etc/environment

# Or create a symlink
sudo ln -s /usr/local/bin/pm2 /usr/bin/pm2
```

### Permission Issues
```bash
# Fix file permissions
sudo chmod +x /usr/share/webmin/pm2-manager/*.cgi
sudo chmod 644 /usr/share/webmin/pm2-manager/config

# Allow webmin user to run PM2
sudo usermod -a -G root webmin
```

### JSON Parsing Errors
Make sure PM2 is updated to the latest version:
```bash
npm update -g pm2
```

## Security Notes

- All PM2 commands are executed with proper error handling
- User confirmation required for destructive actions (delete)
- Process IDs are validated before execution
- Output is properly escaped to prevent XSS

## License

This module is free to use and modify. Created as an enhanced PM2 management interface for Webmin.

## Support

For issues or feature requests, please check:
1. PM2 is properly installed and accessible
2. Webmin has proper permissions to execute PM2 commands
3. All CGI files have execute permissions
4. Module is properly installed in Webmin
