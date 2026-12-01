# Contabo VPS Deployment Guide 🚀

Complete guide to deploy your dental chatbot on Contabo VPS.

---

## Prerequisites ✅

- ✅ Contabo VPS (Ubuntu 20.04/22.04 recommended)
- ✅ Root/sudo access
- ✅ Domain name (optional but recommended)
- ✅ SSH access to VPS
- ✅ Git repository pushed to GitHub

---

## Part 1: VPS Initial Setup

### Step 1: Connect to VPS
```bash
# From your local machine
ssh root@your-vps-ip

# Or if using key
ssh -i your-key.pem root@your-vps-ip
```

### Step 2: Update System
```bash
# Update package list
sudo apt update

# Upgrade packages
sudo apt upgrade -y

# Install essential tools
sudo apt install -y git curl wget nano ufw
```

### Step 3: Create Non-Root User (Recommended)
```bash
# Create user
adduser chatbot
usermod -aG sudo chatbot

# Switch to new user
su - chatbot
```

---

## Part 2: Install Python & Dependencies

### Step 1: Install Python 3.11+
```bash
# Add deadsnakes PPA
sudo add-apt-repository ppa:deadsnakes/ppa -y
sudo apt update

# Install Python 3.11
sudo apt install -y python3.11 python3.11-venv python3.11-dev

# Install pip
sudo apt install -y python3-pip

# Verify
python3.11 --version
pip3 --version
```

### Step 2: Clone Repository
```bash
# Navigate to home
cd ~

# Clone your repo
git clone https://github.com/MohdAjeej/chatbot-.git

# Navigate to project
cd chatbot-/dental-chatbot/backend-python
```

### Step 3: Create Virtual Environment
```bash
# Create venv
python3.11 -m venv venv

# Activate
source venv/bin/activate

# Upgrade pip
pip install --upgrade pip

# Install dependencies
pip install -r requirements.txt
```

---

## Part 3: Configure Environment

### Step 1: Create .env File
```bash
# Create .env file
nano .env

# Add these variables:
GROQ_API_KEY=your_actual_groq_api_key_here
GROQ_MODEL=openai/gpt-oss-120b
WEBSITE_CONTEXT=both

# Save: Ctrl+O, Enter, Ctrl+X
```

### Step 2: Test Backend
```bash
# Test run
uvicorn app.main:app --host 0.0.0.0 --port 8000

# Test in browser or another terminal:
curl http://your-vps-ip:8000/health

# Should return: {"status":"ok"}

# Stop with Ctrl+C
```

---

## Part 4: Setup Systemd Service (Auto-start)

### Step 1: Create Service File
```bash
sudo nano /etc/systemd/system/chatbot.service
```

### Step 2: Add Service Configuration
```ini
[Unit]
Description=Dental Chatbot Backend (FastAPI)
After=network.target

[Service]
Type=simple
User=chatbot
WorkingDirectory=/home/chatbot/chatbot-/dental-chatbot/backend-python
Environment="PATH=/home/chatbot/chatbot-/dental-chatbot/backend-python/venv/bin"
ExecStart=/home/chatbot/chatbot-/dental-chatbot/backend-python/venv/bin/uvicorn app.main:app --host 0.0.0.0 --port 8000
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

**Important:** Replace `chatbot` with your actual username if different!

### Step 3: Enable & Start Service
```bash
# Reload systemd
sudo systemctl daemon-reload

# Enable service (auto-start on boot)
sudo systemctl enable chatbot.service

# Start service
sudo systemctl start chatbot.service

# Check status
sudo systemctl status chatbot.service

# Should show "active (running)"
```

### Step 4: Service Management Commands
```bash
# Start
sudo systemctl start chatbot.service

# Stop
sudo systemctl stop chatbot.service

# Restart
sudo systemctl restart chatbot.service

# View logs
sudo journalctl -u chatbot.service -f

# Check status
sudo systemctl status chatbot.service
```

---

## Part 5: Setup Nginx (Reverse Proxy)

### Step 1: Install Nginx
```bash
sudo apt install -y nginx
```

### Step 2: Configure Nginx
```bash
sudo nano /etc/nginx/sites-available/chatbot
```

### Step 3: Add Configuration

#### Without Domain (IP only):
```nginx
server {
    listen 80;
    server_name your-vps-ip;

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection 'upgrade';
        proxy_set_header Host $host;
        proxy_cache_bypass $http_upgrade;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

#### With Domain:
```nginx
server {
    listen 80;
    server_name api.yourdomain.com;

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection 'upgrade';
        proxy_set_header Host $host;
        proxy_cache_bypass $http_upgrade;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

### Step 4: Enable Site
```bash
# Create symlink
sudo ln -s /etc/nginx/sites-available/chatbot /etc/nginx/sites-enabled/

# Remove default site (optional)
sudo rm /etc/nginx/sites-enabled/default

# Test configuration
sudo nginx -t

# Should show: "syntax is ok" and "test is successful"

# Restart Nginx
sudo systemctl restart nginx

# Enable auto-start
sudo systemctl enable nginx
```

---

## Part 6: Setup SSL (HTTPS) with Let's Encrypt

### Step 1: Install Certbot
```bash
sudo apt install -y certbot python3-certbot-nginx
```

### Step 2: Get SSL Certificate
```bash
# Replace with your domain
sudo certbot --nginx -d api.yourdomain.com

# Follow prompts:
# - Enter email
# - Agree to terms
# - Choose redirect HTTP to HTTPS (option 2)
```

### Step 3: Auto-Renewal
```bash
# Test renewal
sudo certbot renew --dry-run

# Certbot auto-renews via systemd timer
sudo systemctl status certbot.timer
```

---

## Part 7: Setup Firewall (UFW)

```bash
# Allow SSH (IMPORTANT - do this first!)
sudo ufw allow ssh
sudo ufw allow 22/tcp

# Allow HTTP & HTTPS
sudo ufw allow 'Nginx Full'
sudo ufw allow 80/tcp
sudo ufw allow 443/tcp

# Enable firewall
sudo ufw enable

# Check status
sudo ufw status

# Should show:
# 22/tcp                     ALLOW
# 80/tcp                     ALLOW
# 443/tcp                    ALLOW
```

---

## Part 8: Deploy Frontend Widget

### Option 1: Serve from Same VPS
```bash
# Navigate to widget folder
cd ~/chatbot-/dental-chatbot/widget

# Serve with nginx (already configured above)
# Just copy files to nginx html directory
sudo mkdir -p /var/www/chatbot
sudo cp -r * /var/www/chatbot/

# Update nginx config to serve static files
sudo nano /etc/nginx/sites-available/chatbot
```

Add this location block:
```nginx
location /widget {
    alias /var/www/chatbot;
    try_files $uri $uri/ =404;
}
```

Restart nginx:
```bash
sudo nginx -t
sudo systemctl restart nginx
```

### Option 2: Use CDN (Recommended)
Upload widget files to CDN (Cloudflare, AWS S3, etc.) and link from there.

---

## Part 9: Update Widget Configuration

### On Your Website:
```html
<link rel="stylesheet" href="http://your-vps-ip/widget/chat-widget.css">
<script src="http://your-vps-ip/widget/chat-widget.js"></script>
<script>
  const chatWidget = new ChatWidget({
    apiEndpoint: 'http://your-vps-ip/api/chat',
    // OR with domain & SSL:
    // apiEndpoint: 'https://api.yourdomain.com/api/chat',
    context: 'wellness',
    position: 'bottom-right'
  });
</script>
```

---

## Part 10: Post-Deployment Tasks

### 1. Test API Endpoints
```bash
# Health check
curl http://your-vps-ip/health

# Or with domain
curl https://api.yourdomain.com/health

# Should return: {"status":"ok"}
```

### 2. Test Chat Endpoint
```bash
curl -X POST http://your-vps-ip/api/chat \
  -H "Content-Type: application/json" \
  -d '{
    "message": "kesar honey",
    "context": "wellness"
  }'

# Should return chatbot response
```

### 3. Update CORS Settings
```bash
# Edit main.py
nano ~/chatbot-/dental-chatbot/backend-python/app/main.py

# Update allow_origins to your domain:
allow_origins=[
    "https://yourdomain.com",
    "https://api.yourdomain.com",
    # Remove localhost in production
],

# Restart service
sudo systemctl restart chatbot.service
```

---

## Part 11: Monitoring & Maintenance

### View Backend Logs
```bash
# Real-time logs
sudo journalctl -u chatbot.service -f

# Last 100 lines
sudo journalctl -u chatbot.service -n 100

# Today's logs
sudo journalctl -u chatbot.service --since today
```

### View Nginx Logs
```bash
# Access logs
sudo tail -f /var/log/nginx/access.log

# Error logs
sudo tail -f /var/log/nginx/error.log
```

### System Resources
```bash
# CPU & Memory usage
htop

# Disk usage
df -h

# Service status
sudo systemctl status chatbot.service
sudo systemctl status nginx
```

### Restart Services
```bash
# Restart backend
sudo systemctl restart chatbot.service

# Restart nginx
sudo systemctl restart nginx

# Restart both
sudo systemctl restart chatbot.service nginx
```

---

## Part 12: Update Deployment

When you push new code to GitHub:

```bash
# SSH to VPS
ssh chatbot@your-vps-ip

# Navigate to project
cd ~/chatbot-/dental-chatbot/backend-python

# Pull latest changes
git pull origin main

# Activate venv
source venv/bin/activate

# Install any new dependencies
pip install -r requirements.txt

# Restart service
sudo systemctl restart chatbot.service

# Check status
sudo systemctl status chatbot.service
```

---

## Part 13: Backup Strategy

### Automatic Backup Script
```bash
# Create backup script
nano ~/backup-chatbot.sh
```

Add:
```bash
#!/bin/bash
BACKUP_DIR="/home/chatbot/backups"
DATE=$(date +%Y%m%d_%H%M%S)

mkdir -p $BACKUP_DIR

# Backup knowledge base
cp ~/chatbot-/dental-chatbot/backend-python/app/data/manual_knowledge.json \
   $BACKUP_DIR/manual_knowledge_$DATE.json

# Backup .env
cp ~/chatbot-/dental-chatbot/backend-python/.env \
   $BACKUP_DIR/env_$DATE.backup

echo "Backup completed: $DATE"

# Keep only last 7 days
find $BACKUP_DIR -name "*.json" -mtime +7 -delete
find $BACKUP_DIR -name "*.backup" -mtime +7 -delete
```

Make executable:
```bash
chmod +x ~/backup-chatbot.sh
```

Setup cron (daily backup):
```bash
crontab -e

# Add this line (runs daily at 2 AM):
0 2 * * * /home/chatbot/backup-chatbot.sh
```

---

## Troubleshooting

### Service Won't Start
```bash
# Check logs
sudo journalctl -u chatbot.service -n 50

# Common issues:
# 1. Port already in use - change port in service file
# 2. Python path wrong - verify venv path
# 3. .env missing - create .env file
```

### 502 Bad Gateway
```bash
# Backend not running
sudo systemctl status chatbot.service
sudo systemctl start chatbot.service

# Wrong port in nginx config
# Check nginx config matches backend port
```

### CORS Errors
```bash
# Update app/main.py CORS settings
# Add your domain to allow_origins
# Restart service
sudo systemctl restart chatbot.service
```

### SSL Certificate Issues
```bash
# Check certificate status
sudo certbot certificates

# Renew manually
sudo certbot renew

# Check nginx SSL config
sudo nginx -t
```

---

## Quick Reference Commands

```bash
# Start/Stop/Restart
sudo systemctl start chatbot.service
sudo systemctl stop chatbot.service
sudo systemctl restart chatbot.service

# View logs
sudo journalctl -u chatbot.service -f

# Update code
cd ~/chatbot-/dental-chatbot/backend-python
git pull
sudo systemctl restart chatbot.service

# Check status
sudo systemctl status chatbot.service
sudo systemctl status nginx

# Test API
curl http://your-vps-ip/health
```

---

## Security Best Practices

1. ✅ Use non-root user for service
2. ✅ Enable UFW firewall
3. ✅ Use SSL/HTTPS (Let's Encrypt)
4. ✅ Keep .env secure (never commit to Git)
5. ✅ Regular system updates: `sudo apt update && sudo apt upgrade`
6. ✅ Monitor logs regularly
7. ✅ Setup fail2ban (optional but recommended)
8. ✅ Use SSH keys instead of passwords

---

## Performance Optimization

### 1. Enable Gzip in Nginx
```nginx
# Add to nginx.conf
gzip on;
gzip_types text/plain text/css application/json application/javascript;
```

### 2. Add Caching Headers
```nginx
location /widget {
    expires 7d;
    add_header Cache-Control "public, immutable";
}
```

### 3. Rate Limiting (Already in backend)
Backend has rate limiting enabled - 100 requests per minute per IP.

---

## Cost Estimate (Contabo VPS)

| Plan | RAM | CPU | Storage | Cost |
|------|-----|-----|---------|------|
| VPS S | 4GB | 2 cores | 50GB | €4.50/month |
| VPS M | 8GB | 4 cores | 100GB | €8.50/month |
| VPS L | 16GB | 6 cores | 200GB | €14.50/month |

**Recommended:** VPS S (€4.50/month) - sufficient for < 10,000 requests/day

---

## ✅ Deployment Checklist

- [ ] VPS provisioned and accessible via SSH
- [ ] System updated and essential tools installed
- [ ] Python 3.11 installed
- [ ] Repository cloned from GitHub
- [ ] Virtual environment created and dependencies installed
- [ ] .env file configured with API keys
- [ ] Systemd service created and enabled
- [ ] Backend service running (port 8000)
- [ ] Nginx installed and configured
- [ ] Firewall (UFW) configured
- [ ] SSL certificate installed (if using domain)
- [ ] Widget files deployed
- [ ] API endpoints tested
- [ ] CORS settings updated
- [ ] Backup script setup
- [ ] Monitoring in place

---

## Support

**Documentation:**
- FastAPI: https://fastapi.tiangolo.com
- Nginx: https://nginx.org/en/docs/
- Let's Encrypt: https://letsencrypt.org/docs/

**Your Setup:**
- VPS IP: `your-vps-ip`
- API Endpoint: `http://your-vps-ip/api/chat`
- Health Check: `http://your-vps-ip/health`
- Widget: `http://your-vps-ip/widget/`

---

**Deployment Complete!** 🎉

Your chatbot is now live on Contabo VPS!
