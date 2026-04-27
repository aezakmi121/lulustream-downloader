# 🚀 Hostinger VPS Setup Guide

This guide will walk you through deploying the LuluStream Downloader Bot on your Hostinger VPS.

## Step-by-Step Setup

### Step 1: SSH into Your VPS

Open Command Prompt (Windows) or Terminal (Mac/Linux):

```bash
ssh root@76.13.212.116
```

Enter your VPS root password when prompted.

### Step 2: Update System

```bash
apt update
apt upgrade -y
```

### Step 3: Install Required Packages

```bash
# Install Python and pip
apt install -y python3 python3-pip

# Install Chrome/Chromium for Selenium
apt install -y chromium-browser

# Install git (if not already installed)
apt install -y git

# Install FFmpeg (optional, for video processing)
apt install -y ffmpeg
```

### Step 4: Clone the Repository

```bash
cd /home
git clone https://github.com/aezakmi121/lulustream-downloader.git
cd lulustream-downloader
```

### Step 5: Install Python Dependencies

```bash
pip install -r requirements.txt
```

This will install:
- python-telegram-bot
- selenium
- yt-dlp
- requests
- beautifulsoup4
- python-dotenv
- webdriver-manager

### Step 6: Create `.env` File

```bash
nano .env
```

Paste this content (replace YOUR_BOT_TOKEN with your actual token):

```env
TELEGRAM_BOT_TOKEN=YOUR_BOT_TOKEN
TELEGRAM_USER_ID=991495806

VIDEO_TIMEOUT=1800
MAX_VIDEO_SIZE=50
CLEANUP_HOURS=24

DOWNLOAD_DIR=/tmp/lulustream_downloads
LOG_DIR=./logs

HEADLESS_BROWSER=true
BROWSER_TIMEOUT=30

LOG_LEVEL=INFO
```

**To save:** Press `Ctrl+X`, then `Y`, then `Enter`

### Step 7: Test the Bot (Optional)

```bash
python3 bot.py
```

You should see:
```
INFO:root:🤖 Starting LuluStream Downloader Bot...
INFO:root:Authorized User ID: 991495806
```

Press `Ctrl+C` to stop.

### Step 8: Run Bot in Background

```bash
nohup python3 bot.py > bot.log 2>&1 &
```

This starts the bot and keeps it running even if you disconnect.

### Step 9: Verify Bot is Running

```bash
ps aux | grep bot.py
```

You should see the bot process listed.

### Step 10: Test on Telegram

Open Telegram and send your bot:

```
/start
```

You should get a welcome message. Try downloading a video:

```
/download https://gulabihub.com/aditi-mistry-latest-video-full-premium-live/
```

---

## 📝 Useful Commands

### View Bot Logs (Real-time)

```bash
tail -f bot.log
```

### Stop the Bot

```bash
pkill -f "python3 bot.py"
```

### Restart the Bot

```bash
pkill -f "python3 bot.py"
sleep 2
nohup python3 bot.py > bot.log 2>&1 &
```

### Check Free Disk Space

```bash
df -h
```

### Check /tmp Disk Usage

```bash
du -sh /tmp/lulustream_downloads/
```

### Manual Cleanup (Delete old files)

```bash
find /tmp/lulustream_downloads/ -mtime +1 -delete
```

### View Last 50 Lines of Log

```bash
tail -50 bot.log
```

### View Specific Error in Log

```bash
grep "ERROR" bot.log
```

---

## 🔄 Auto-Start Bot on VPS Reboot

To make the bot auto-start after VPS reboots:

### Create a systemd service file:

```bash
sudo nano /etc/systemd/system/lulubot.service
```

Paste this (replace paths if needed):

```ini
[Unit]
Description=LuluStream Downloader Bot
After=network.target

[Service]
Type=simple
User=root
WorkingDirectory=/home/lulustream-downloader
ExecStart=/usr/bin/python3 /home/lulustream-downloader/bot.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

Save with `Ctrl+X`, `Y`, `Enter`

### Enable and start service:

```bash
sudo systemctl daemon-reload
sudo systemctl enable lulubot
sudo systemctl start lulubot
```

### Check service status:

```bash
sudo systemctl status lulubot
```

### View service logs:

```bash
sudo journalctl -u lulubot -f
```

---

## 🐛 Troubleshooting

### Bot not responding after restart?

```bash
ps aux | grep bot.py
tail -f bot.log
```

### Chrome/Selenium errors?

```bash
apt install -y chromium-browser
pip install --upgrade selenium webdriver-manager
```

### Permission denied?

```bash
chmod +x bot.py
chmod -R 755 /home/lulustream-downloader
```

### Port already in use?

The bot uses Telegram API (not local ports), so this shouldn't happen. But if you have port issues:

```bash
netstat -tulpn | grep LISTEN
```

### Out of disk space?

```bash
# Check usage
df -h

# Manual cleanup
rm -rf /tmp/lulustream_downloads/*

# Or set cron job for auto-cleanup:
crontab -e
# Add: 0 2 * * * find /tmp/lulustream_downloads/ -mtime +1 -delete
```

---

## 📊 Monitoring

### Check if bot is alive every hour:

```bash
crontab -e
```

Add this line:

```cron
0 * * * * ps aux | grep "python3 bot.py" | grep -v grep || nohup python3 /home/lulustream-downloader/bot.py > /home/lulustream-downloader/bot.log 2>&1 &
```

This automatically restarts the bot if it crashes.

---

## ✅ You're Done!

Your bot is now running 24/7 on your VPS! 

**Test it:**

Send your bot on Telegram:
```
/download https://gulabihub.com/aditi-mistry-latest-video-full-premium-live/
```

Sit back and watch it download! 🎥✨

---

## 📞 Support

If you encounter issues:

1. Check logs: `tail -f bot.log`
2. Verify bot is running: `ps aux | grep bot.py`
3. Check internet: `ping google.com`
4. Verify Chrome: `which chromium-browser`
5. Test Python: `python3 --version`

---

**Happy downloading!** 🚀
