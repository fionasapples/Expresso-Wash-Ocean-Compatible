@echo off
echo 🚀 DISCORD WASH BOT - NGROK SETUP
echo ==================================
echo.

echo 📍 Setting up ngrok for public access...
echo    Port: 8080
echo    Authtoken: 30ZRYShhHoo2m6glJxdDd6nX0Vu_3kQ28Evxad9MukQVkQrEt
echo.

echo 🔐 Configuring ngrok authtoken...
ngrok.exe config add-authtoken 30ZRYShhHoo2m6glJxdDd6nX0Vu_3kQ28Evxad9MukQVkQrEt

if %ERRORLEVEL% NEQ 0 (
    echo ❌ Failed to configure authtoken
    pause
    exit /b 1
)

echo ✅ Authtoken configured successfully!
echo.

echo 🌐 Starting ngrok tunnel on port 8080...
echo    This will expose your Flask app to the public internet
echo    Press Ctrl+C to stop ngrok
echo.

echo 📋 IMPORTANT NOTES:
echo    - Make sure your Flask app is running on port 8080
echo    - Copy the public URL that ngrok provides
echo    - Use that URL to access your app from anywhere
echo.

pause

echo 🚀 Starting ngrok tunnel...
ngrok.exe http 8080
