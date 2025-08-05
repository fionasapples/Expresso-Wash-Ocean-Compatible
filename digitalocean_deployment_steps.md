# DigitalOcean Deployment Guide - Phase by Phase
## Discord Wash Bot - Dynamic Paths Version

**🎯 METHODICAL DEPLOYMENT WITH COMPREHENSIVE TESTING**

---

## 📋 DEPLOYMENT PHASES

### **PHASE 1: ✅ COMPLETED - Pre-Deployment Verification**
- ✅ All dynamic paths working locally
- ✅ Database connectivity verified (62 clients, 8 users, 42 Splashtop URLs)
- ✅ All modules importing successfully
- ✅ Flask application starting correctly
- ✅ Web interface accessible
- ✅ Authentication system working
- ✅ Splashtop functionality intact

### **PHASE 2: ✅ COMPLETED - Deployment Archive Creation**
- ✅ Clean deployment archive created: `discord-wash-bot-deployment-20250805_115920.zip`
- ✅ 93 production files included, 11 development files excluded
- ✅ 11.40 MB package ready for upload

### **PHASE 3: 🚀 DIGITALOCEAN SERVER PREPARATION**

#### Step 3.1: Connect to DigitalOcean Server
```bash
ssh root@your-server-ip
```

#### Step 3.2: Clean Previous Installation (if exists)
```bash
# Stop any existing services
sudo systemctl stop discord-wash-bot 2>/dev/null || true
sudo systemctl disable discord-wash-bot 2>/dev/null || true

# Remove old service file
sudo rm -f /etc/systemd/system/discord-wash-bot.service

# Clean application directory
sudo rm -rf /opt/discord-wash-bot

# Reload systemd
sudo systemctl daemon-reload

echo "✅ Server cleaned and ready for fresh deployment"
```

#### Step 3.3: Create Application Directory
```bash
sudo mkdir -p /opt/discord-wash-bot
sudo chown $USER:$USER /opt/discord-wash-bot
cd /opt/discord-wash-bot

echo "✅ Application directory created: /opt/discord-wash-bot"
```

#### Step 3.4: Update System Packages
```bash
sudo apt update && sudo apt upgrade -y
sudo apt install -y python3 python3-pip python3-venv unzip curl wget

echo "✅ System packages updated and Python installed"
```

### **PHASE 4: 🚀 APPLICATION DEPLOYMENT**

#### Step 4.1: Upload Deployment Archive
**On your local machine:**
```bash
scp discord-wash-bot-deployment-20250805_115920.zip root@your-server-ip:/opt/discord-wash-bot/
```

**On the server:**
```bash
cd /opt/discord-wash-bot
ls -la  # Verify archive uploaded
echo "✅ Deployment archive uploaded"
```

#### Step 4.2: Extract Application Files
```bash
cd /opt/discord-wash-bot
unzip discord-wash-bot-deployment-20250805_115920.zip
rm discord-wash-bot-deployment-20250805_115920.zip  # Clean up

# Verify extraction
ls -la
echo "✅ Application files extracted"
```

#### Step 4.3: Create Python Virtual Environment
```bash
cd /opt/discord-wash-bot
python3 -m venv venv
source venv/bin/activate

# Verify virtual environment
which python
which pip
echo "✅ Virtual environment created and activated"
```

#### Step 4.4: Install Python Dependencies
```bash
cd /opt/discord-wash-bot
source venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt

echo "✅ Python dependencies installed"
```

### **PHASE 5: 🧪 LINUX COMPATIBILITY TESTING**

#### Step 5.1: Test Database Path Resolution
```bash
cd /opt/discord-wash-bot
source venv/bin/activate

python3 -c "
from webapp_config import DATABASE_PATH
from pathlib import Path
print(f'Database path: {DATABASE_PATH}')
print(f'Path exists: {Path(DATABASE_PATH).exists()}')
print(f'Path is absolute: {Path(DATABASE_PATH).is_absolute()}')
print('✅ Database path resolution working on Linux')
"
```

#### Step 5.2: Test Module Imports
```bash
cd /opt/discord-wash-bot
source venv/bin/activate

python3 -c "
import sys
modules = ['models.database', 'models.user', 'routes.auth', 'webapp_config']
for module in modules:
    try:
        __import__(module)
        print(f'✅ {module}')
    except Exception as e:
        print(f'❌ {module}: {e}')
        sys.exit(1)
print('✅ All critical modules import successfully on Linux')
"
```

#### Step 5.3: Test Flask Application Startup
```bash
cd /opt/discord-wash-bot
source venv/bin/activate

# Test Flask app can initialize
python3 -c "
from app import app
print(f'✅ Flask app created')
print(f'✅ Secret key configured: {bool(app.config.get(\"SECRET_KEY\"))}')
print(f'✅ Database initialized: {hasattr(app, \"db\")}')
print('✅ Flask application ready on Linux')
"
```

#### Step 5.4: Test Database Operations
```bash
cd /opt/discord-wash-bot
source venv/bin/activate

python3 -c "
import sqlite3
from webapp_config import DATABASE_PATH

conn = sqlite3.connect(DATABASE_PATH)
cursor = conn.cursor()

cursor.execute('SELECT COUNT(*) FROM client_master')
clients = cursor.fetchone()[0]

cursor.execute('SELECT COUNT(*) FROM web_users')
users = cursor.fetchone()[0]

cursor.execute('SELECT COUNT(*) FROM client_master WHERE splashtop_url IS NOT NULL AND splashtop_url != \"\"')
splashtop = cursor.fetchone()[0]

conn.close()

print(f'✅ Clients: {clients}')
print(f'✅ Users: {users}')
print(f'✅ Splashtop URLs: {splashtop}')
print('✅ Database operations working on Linux')
"
```

### **PHASE 6: 🌐 WEB SERVICE CONFIGURATION**

#### Step 6.1: Test Manual Flask Startup
```bash
cd /opt/discord-wash-bot
source venv/bin/activate

# Start Flask in background for testing
nohup python3 app.py > flask.log 2>&1 &
FLASK_PID=$!

# Wait for startup
sleep 3

# Test if server responds
curl -I http://localhost:8080
if [ $? -eq 0 ]; then
    echo "✅ Flask server responding on port 8080"
else
    echo "❌ Flask server not responding"
    cat flask.log
fi

# Stop test server
kill $FLASK_PID 2>/dev/null || true
```

#### Step 6.2: Create Systemd Service
```bash
sudo tee /etc/systemd/system/discord-wash-bot.service > /dev/null << 'EOF'
[Unit]
Description=Discord Wash Bot Web Application
After=network.target

[Service]
Type=simple
User=root
WorkingDirectory=/opt/discord-wash-bot
Environment=PATH=/opt/discord-wash-bot/venv/bin
ExecStart=/opt/discord-wash-bot/venv/bin/python app.py
Restart=always
RestartSec=3
StandardOutput=journal
StandardError=journal

[Install]
WantedBy=multi-user.target
EOF

echo "✅ Systemd service file created"
```

#### Step 6.3: Enable and Start Service
```bash
sudo systemctl daemon-reload
sudo systemctl enable discord-wash-bot
sudo systemctl start discord-wash-bot

# Wait for startup
sleep 5

# Check service status
sudo systemctl status discord-wash-bot --no-pager
echo "✅ Service status checked"
```

#### Step 6.4: Verify Service is Running
```bash
# Test local HTTP response
curl -I http://localhost:8080
if [ $? -eq 0 ]; then
    echo "✅ Service responding on localhost:8080"
else
    echo "❌ Service not responding - checking logs"
    sudo journalctl -u discord-wash-bot --no-pager -n 20
fi
```

### **PHASE 7: 🌍 PUBLIC ACCESS CONFIGURATION**

#### Step 7.1: Install and Configure Ngrok
```bash
# Download and install ngrok
curl -s https://ngrok-agent.s3.amazonaws.com/ngrok.asc | sudo tee /etc/apt/trusted.gpg.d/ngrok.asc >/dev/null
echo "deb https://ngrok-agent.s3.amazonaws.com buster main" | sudo tee /etc/apt/sources.list.d/ngrok.list
sudo apt update && sudo apt install ngrok

# Authenticate ngrok (you'll need your auth token)
ngrok config add-authtoken YOUR_NGROK_AUTH_TOKEN

echo "✅ Ngrok installed and authenticated"
```

#### Step 7.2: Start Ngrok Tunnel
```bash
# Start ngrok in background
nohup ngrok http 8080 > ngrok.log 2>&1 &

# Wait for startup
sleep 3

# Get public URL
curl -s http://localhost:4040/api/tunnels | grep -o 'https://[^"]*\.ngrok-free\.app'

echo "✅ Ngrok tunnel active - check URL above"
```

### **PHASE 8: 🧪 PRODUCTION TESTING**

#### Step 8.1: Test Public URL Access
```bash
# Get ngrok URL
NGROK_URL=$(curl -s http://localhost:4040/api/tunnels | grep -o 'https://[^"]*\.ngrok-free\.app')

if [ ! -z "$NGROK_URL" ]; then
    echo "Testing public URL: $NGROK_URL"
    curl -I "$NGROK_URL"
    if [ $? -eq 0 ]; then
        echo "✅ Public URL accessible"
    else
        echo "❌ Public URL not accessible"
    fi
else
    echo "❌ Could not get ngrok URL"
fi
```

#### Step 8.2: Test Authentication Flow
```bash
echo "🧪 Manual testing required:"
echo "1. Open the ngrok URL in your browser"
echo "2. Test login with username: whenthepawn24"
echo "3. Verify dashboard loads"
echo "4. Test client management features"
echo "5. Test Splashtop session launching"
```

### **PHASE 9: ✅ DEPLOYMENT VERIFICATION**

#### Step 9.1: Final System Check
```bash
echo "🎯 FINAL DEPLOYMENT VERIFICATION:"
echo "================================="

# Service status
echo "Service Status:"
sudo systemctl is-active discord-wash-bot
sudo systemctl is-enabled discord-wash-bot

# Port check
echo "Port 8080 Status:"
netstat -tlnp | grep :8080

# Log check
echo "Recent Logs:"
sudo journalctl -u discord-wash-bot --no-pager -n 5

# Ngrok status
echo "Ngrok Status:"
curl -s http://localhost:4040/api/tunnels | grep -o 'https://[^"]*\.ngrok-free\.app'

echo "✅ Deployment verification complete"
```

---

## 🎉 SUCCESS CRITERIA

**Deployment is successful when:**
- ✅ All Linux compatibility tests pass
- ✅ Flask service starts and stays running
- ✅ Local HTTP requests return 200/302
- ✅ Ngrok tunnel is active and accessible
- ✅ Public URL loads the login page
- ✅ Authentication works with existing users
- ✅ Dashboard and client management function
- ✅ Splashtop session launching works

---

## 🚨 TROUBLESHOOTING

**If service fails to start:**
```bash
sudo journalctl -u discord-wash-bot --no-pager -n 50
```

**If database errors occur:**
```bash
ls -la /opt/discord-wash-bot/client_tracking.db
python3 -c "from webapp_config import DATABASE_PATH; print(DATABASE_PATH)"
```

**If imports fail:**
```bash
cd /opt/discord-wash-bot && source venv/bin/activate
python3 -c "import sys; print('\n'.join(sys.path))"
```

---

**🎯 Ready to proceed with Phase 3: DigitalOcean Server Preparation?**
