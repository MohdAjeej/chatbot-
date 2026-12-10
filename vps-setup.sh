#!/bin/bash

# Dental Chatbot - Contabo VPS Quick Setup Script
# Run this on your VPS after SSH login

echo "======================================"
echo "Dental Chatbot VPS Setup"
echo "======================================"
echo ""

# Check if running as root
if [ "$EUID" -eq 0 ]; then 
    echo "⚠️  Please run as non-root user (not root)"
    echo "Create user: adduser chatbot"
    echo "Add sudo: usermod -aG sudo chatbot"
    echo "Switch: su - chatbot"
    exit 1
fi

echo "✅ Running as: $(whoami)"
echo ""

# Update system
echo "📦 Updating system packages..."
sudo apt update && sudo apt upgrade -y

# Install essentials
echo "🔧 Installing essential tools..."
sudo apt install -y git curl wget nano ufw

# Install Python 3.11
echo "🐍 Installing Python 3.11..."
sudo add-apt-repository ppa:deadsnakes/ppa -y
sudo apt update
sudo apt install -y python3.11 python3.11-venv python3.11-dev python3-pip

# Verify Python
python3.11 --version

# Clone repository
echo "📥 Cloning repository..."
cd ~
if [ -d "chatbot-" ]; then
    echo "⚠️  Repository already exists. Pulling latest..."
    cd chatbot-/dental-chatbot/backend-python
    git pull origin main
else
    git clone https://github.com/MohdAjeej/chatbot-.git
    cd chatbot-/dental-chatbot/backend-python
fi

# Create virtual environment
echo "🔨 Creating virtual environment..."
python3.11 -m venv venv
source venv/bin/activate

# Install dependencies
echo "📚 Installing Python dependencies..."
pip install --upgrade pip
pip install -r requirements.txt

# Create .env file
echo "⚙️  Creating .env file..."
if [ ! -f .env ]; then
    cat > .env << EOL
GROQ_API_KEY=your_groq_api_key_here
GROQ_MODEL=openai/gpt-oss-120b
WEBSITE_CONTEXT=both
EOL
    echo "✅ .env file created"
    echo "⚠️  IMPORTANT: Edit .env and add your Groq API key!"
    echo "   nano .env"
else
    echo "⚠️  .env file already exists"
fi

# Create systemd service
echo "🚀 Creating systemd service..."
SERVICE_FILE="/etc/systemd/system/chatbot.service"
USERNAME=$(whoami)
WORKDIR="$(pwd)"
VENV_PATH="$WORKDIR/venv"

sudo tee $SERVICE_FILE > /dev/null << EOL
[Unit]
Description=Dental Chatbot Backend (FastAPI)
After=network.target

[Service]
Type=simple
User=$USERNAME
WorkingDirectory=$WORKDIR
Environment="PATH=$VENV_PATH/bin"
ExecStart=$VENV_PATH/bin/uvicorn app.main:app --host 0.0.0.0 --port 8000
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
EOL

echo "✅ Systemd service created"

# Enable and start service
echo "▶️  Enabling and starting service..."
sudo systemctl daemon-reload
sudo systemctl enable chatbot.service
sudo systemctl start chatbot.service

# Check service status
sleep 2
sudo systemctl status chatbot.service --no-pager

# Install Nginx
echo "🌐 Installing Nginx..."
sudo apt install -y nginx

# Get server IP
SERVER_IP=$(curl -s ifconfig.me)
echo "📍 Your server IP: $SERVER_IP"

# Create Nginx config
echo "⚙️  Creating Nginx configuration..."
NGINX_CONFIG="/etc/nginx/sites-available/chatbot"
sudo tee $NGINX_CONFIG > /dev/null << EOL
server {
    listen 80;
    server_name $SERVER_IP;

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_http_version 1.1;
        proxy_set_header Upgrade \$http_upgrade;
        proxy_set_header Connection 'upgrade';
        proxy_set_header Host \$host;
        proxy_cache_bypass \$http_upgrade;
        proxy_set_header X-Real-IP \$remote_addr;
        proxy_set_header X-Forwarded-For \$proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto \$scheme;
    }
}
EOL

# Enable site
sudo ln -sf $NGINX_CONFIG /etc/nginx/sites-enabled/
sudo rm -f /etc/nginx/sites-enabled/default

# Test Nginx config
echo "🧪 Testing Nginx configuration..."
sudo nginx -t

# Restart Nginx
echo "🔄 Restarting Nginx..."
sudo systemctl restart nginx
sudo systemctl enable nginx

# Configure firewall
echo "🔥 Configuring firewall..."
sudo ufw --force enable
sudo ufw allow ssh
sudo ufw allow 22/tcp
sudo ufw allow 80/tcp
sudo ufw allow 443/tcp
sudo ufw allow 'Nginx Full'
sudo ufw status

echo ""
echo "======================================"
echo "✅ Setup Complete!"
echo "======================================"
echo ""
echo "🌐 Your chatbot is now live at:"
echo "   http://$SERVER_IP"
echo ""
echo "🧪 Test API:"
echo "   curl http://$SERVER_IP/health"
echo ""
echo "📝 Next Steps:"
echo "   1. Edit .env file and add your Groq API key:"
echo "      nano $(pwd)/.env"
echo ""
echo "   2. Restart service:"
echo "      sudo systemctl restart chatbot.service"
echo ""
echo "   3. View logs:"
echo "      sudo journalctl -u chatbot.service -f"
echo ""
echo "   4. (Optional) Setup SSL with domain:"
echo "      sudo apt install certbot python3-certbot-nginx"
echo "      sudo certbot --nginx -d yourdomain.com"
echo ""
echo "📚 Full documentation: CONTABO-VPS-DEPLOYMENT.md"
echo ""
echo "======================================"
