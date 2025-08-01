# Webmin Module Packaging Guide

## 📦 Creating a Webmin Module Package (.wbm.gz)

Based on official Webmin documentation, modules must be packaged as compressed TAR files.

### 🎯 **Quick Steps:**

#### **On Windows (Current System):**
1. Run the batch script:
   ```cmd
   create-wbm-package.bat
   ```
   
2. **Alternative (Manual):**
   - Create folder named `pm2`
   - Copy all these files into `pm2/` folder:
     - `index.cgi`
     - `action.cgi`
     - `logs.cgi`
     - `monitor.cgi`
     - `restart.cgi`
     - `module.info`
     - `config`
     - `pm2-lib.pl`
     - `module_info.pl`
   - Compress as `pm2.tar.gz` (using 7-Zip, WinRAR, etc.)
   - Rename to `pm2.wbm.gz`

#### **On Ubuntu Server:**
1. Upload the `pm2.wbm.gz` file to your server
2. Use the bash script:
   ```bash
   chmod +x create-wbm-package.sh
   ./create-wbm-package.sh
   ```

### 🌐 **Installing in Webmin:**

1. **Access Webmin:** `https://your-server:10000`
2. **Navigate to:** Webmin Configuration → Webmin Modules
3. **Click:** "Install Module"
4. **Select:** "From uploaded file"
5. **Choose:** `pm2.wbm.gz`
6. **Click:** "Install Module"

### 📍 **After Installation:**
- **Module Location:** System → PM2 Process Manager
- **Direct URL:** `https://your-server:10000/pm2/`

### 🔧 **Package Structure:**
```
pm2.wbm.gz
└── pm2/
    ├── index.cgi           # Main interface
    ├── action.cgi          # Process actions
    ├── logs.cgi            # Log viewer
    ├── monitor.cgi         # Real-time monitor
    ├── restart.cgi         # Restart functionality
    ├── module.info         # Module metadata
    ├── config              # Module configuration
    ├── pm2-lib.pl          # Common functions
    └── module_info.pl      # Module info function
```

### ✅ **Requirements:**
- PM2 installed on server: `npm install -g pm2`
- Webmin with system administration access
- Proper file permissions (script handles this)

### 🔍 **Troubleshooting:**
- **Module doesn't appear:** Go to Webmin Configuration → Webmin Modules → Refresh Modules
- **Permission errors:** Ensure PM2 is accessible to webmin user
- **Command not found:** Create symlink: `sudo ln -s /usr/local/bin/pm2 /usr/bin/pm2`

This is the **official Webmin way** to install modules!
