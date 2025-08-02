@echo off
REM create-wbm-package.bat
REM Creates a proper Webmin module package (.wbm.gz) on Windows

echo 📦 Creating Webmin PM2 Module Package
echo ====================================

set MODULE_NAME=pm2
set PACKAGE_NAME=pm2.wbm.gz
set TEMP_DIR=%TEMP%\webmin_module_build
set MODULE_DIR=%TEMP_DIR%\%MODULE_NAME%

echo 🧹 Cleaning up previous builds...
if exist "%TEMP_DIR%" rmdir /S /Q "%TEMP_DIR%"
mkdir "%MODULE_DIR%"

echo 📋 Copying module files to package structure...

copy index.cgi "%MODULE_DIR%\" >nul 2>&1 && echo ✅ index.cgi
copy action.cgi "%MODULE_DIR%\" >nul 2>&1 && echo ✅ action.cgi
copy logs.cgi "%MODULE_DIR%\" >nul 2>&1 && echo ✅ logs.cgi
REM copy monitor.cgi "%MODULE_DIR%\" >nul 2>&1 && echo ✅ monitor.cgi (removed - redundant with enhanced index.cgi)
copy restart.cgi "%MODULE_DIR%\" >nul 2>&1 && echo ✅ restart.cgi
copy simple-logs.cgi "%MODULE_DIR%\" >nul 2>&1 && echo ✅ simple-logs.cgi
copy api-stats.cgi "%MODULE_DIR%\" >nul 2>&1 && echo ✅ api-stats.cgi
copy api-status.cgi "%MODULE_DIR%\" >nul 2>&1 && echo ✅ api-status.cgi
copy module.info "%MODULE_DIR%\" >nul 2>&1 && echo ✅ module.info
copy config "%MODULE_DIR%\" >nul 2>&1 && echo ✅ config
copy pm2-lib.pl "%MODULE_DIR%\" >nul 2>&1 && echo ✅ pm2-lib.pl
copy module_info.pl "%MODULE_DIR%\" >nul 2>&1 && echo ✅ module_info.pl
copy README.md "%MODULE_DIR%\" >nul 2>&1 && echo ✅ README.md

echo.
echo 📁 Package contents:
dir "%MODULE_DIR%"

echo.
echo 📦 Creating TAR package...

REM Check if tar is available (Windows 10+ has built-in tar)
tar --version >nul 2>&1
if %errorlevel% == 0 (
    cd /D "%TEMP_DIR%"
    tar czf "%PACKAGE_NAME%" "%MODULE_NAME%"
    if exist "%PACKAGE_NAME%" (
        echo ✅ Package created successfully: %TEMP_DIR%\%PACKAGE_NAME%
        copy "%PACKAGE_NAME%" "%CD%\%PACKAGE_NAME%" >nul 2>&1
        
        echo.
        echo 🎉 Webmin module package ready!
        echo 📍 Package location: %TEMP_DIR%\%PACKAGE_NAME%
        echo.
        echo 📖 Installation instructions:
        echo 1. Upload %PACKAGE_NAME% to your Ubuntu server
        echo 2. Open Webmin web interface
        echo 3. Go to: Webmin Configuration → Webmin Modules  
        echo 4. Click 'Install Module'
        echo 5. Select 'From uploaded file'
        echo 6. Upload: %PACKAGE_NAME%
        echo 7. Click 'Install Module'
        echo.
        echo ✅ Your PM2 module will appear under System → PM2
    ) else (
        echo ❌ Failed to create package
    )
) else (
    echo ❌ TAR command not available on this Windows system
    echo 💡 Alternative: Use 7-Zip or WinRAR to create %MODULE_NAME%.tar.gz
    echo    1. Create folder named '%MODULE_NAME%'
    echo    2. Copy all files into that folder
    echo    3. Compress as TAR.GZ format
    echo    4. Rename to %PACKAGE_NAME%
)

echo.
echo Done! 🚀
pause
