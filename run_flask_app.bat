@echo off
echo 🚀 DISCORD WASH BOT - FLASK APP STARTUP
echo =======================================
echo.

echo 📍 Starting Flask app on port 8080...
echo    Local URL: http://localhost:8080
echo    After starting, run run_ngrok.bat for public access
echo.

echo 🔧 Setting Flask environment variables...
set FLASK_APP=app.py
set FLASK_ENV=development
set FLASK_DEBUG=1

echo ✅ Environment configured!
echo.

echo 🚀 Starting Flask development server...
echo    Press Ctrl+C to stop the server
echo.

pause

python app.py --host=0.0.0.0 --port=8080
