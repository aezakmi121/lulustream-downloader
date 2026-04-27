# 🎥 LuluStream Downloader Bot

A Telegram bot that automatically downloads videos from any website with embedded Lulustream player.

## ✨ Features

- ✅ Automatic extraction of Lulustream links from any webpage
- ✅ Direct video download from HLS streams
- ✅ Telegram integration for instant delivery
- ✅ Auto-cleanup of temporary files (24 hours)
- ✅ Support for videos up to 50MB via Telegram
- ✅ Download link for larger files
- ✅ Headless browser automation (Selenium)
- ✅ Fast downloads with yt-dlp

## 📋 Prerequisites

- Python 3.8+
- Google Chrome/Chromium browser
- pip (Python package manager)
- Telegram Bot Token (get from [@BotFather](https://t.me/BotFather))

## 🚀 Quick Start

### 1. Clone the Repository

```bash
git clone https://github.com/aezakmi121/lulustream-downloader.git
cd lulustream-downloader
```

### 2. Create `.env` File

Copy the provided `.env` template and add your credentials:

```bash
cp .env.example .env
```

Edit `.env` and add your bot token:

```env
TELEGRAM_BOT_TOKEN=your_bot_token_here
TELEGRAM_USER_ID=991495806
```

**How to get your Bot Token:**
1. Open Telegram and search for [@BotFather](https://t.me/BotFather)
2. Send `/newbot` command
3. Follow the steps and receive your token
4. Copy the token and paste in `.env`

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

If on Ubuntu/Debian, also install Chrome:

```bash
sudo apt-get install -y chromium-browser
```

### 4. Run the Bot

```bash
python bot.py
```

You should see:
```
INFO:root:🤖 Starting LuluStream Downloader Bot...
INFO:root:Authorized User ID: 991495806
```

## 📱 Usage

Send the bot any URL that contains embedded Lulustream video:

### Via Telegram:

```
/download https://gulabihub.com/aditi-mistry-latest-video-full-premium-live/
```

Or just send the URL directly:

```
https://example.com/video-page
```

### What happens:

1. Bot extracts the Lulustream embed link
2. Opens the video player in headless browser
3. Extracts the HLS stream URL
4. Downloads the video with yt-dlp
5. Sends it to you on Telegram (< 50MB) or provides download link (> 50MB)

## 📁 Project Structure

```
lulustream-downloader/
├── bot.py              # Main bot logic & Telegram handlers
├── downloader.py       # Video download orchestration
├── extractor.py        # Meta tag extraction
├── requirements.txt    # Python dependencies
├── .env               # Configuration (create from .env.example)
└── README.md          # This file
```

## ⚙️ Configuration

Edit `.env` to customize:

```env
# Telegram Bot
TELEGRAM_BOT_TOKEN=your_token
TELEGRAM_USER_ID=991495806

# Download Settings
VIDEO_TIMEOUT=1800              # Timeout for downloads (seconds)
MAX_VIDEO_SIZE=50               # Max size to send via Telegram (MB)
CLEANUP_HOURS=24                # Auto-delete old files (hours)

# Storage
DOWNLOAD_DIR=/tmp/lulustream_downloads

# Browser
HEADLESS_BROWSER=true
BROWSER_TIMEOUT=30
```

## 🔧 VPS Deployment (Hostinger)

### SSH into your VPS:

```bash
ssh root@your_vps_ip
```

### Clone and setup:

```bash
cd /home
git clone https://github.com/aezakmi121/lulustream-downloader.git
cd lulustream-downloader
pip install -r requirements.txt
```

### Create `.env`:

```bash
nano .env
```

Paste (replace with your token):

```env
TELEGRAM_BOT_TOKEN=your_bot_token_here
TELEGRAM_USER_ID=991495806
```

Save with `Ctrl+X`, then `Y`, then `Enter`

### Run bot in background:

```bash
nohup python bot.py > bot.log 2>&1 &
```

### Check if running:

```bash
ps aux | grep bot.py
```

### View logs:

```bash
tail -f bot.log
```

### Stop bot:

```bash
pkill -f "python bot.py"
```

## 📊 Supported Sites

Any website with embedded Lulustream player, including:

- gulabihub.com
- Any site with `<meta itemprop="embedURL" content="https://luluvdo.com/...">`
- Any site with iframe to luluvdo.com

## 🐛 Troubleshooting

### Bot not responding?

Check if running:
```bash
ps aux | grep bot.py
```

Check logs:
```bash
tail -f bot.log
```

### Chrome not found?

Install Chromium:
```bash
sudo apt-get install -y chromium-browser
# or
sudo apt-get install -y google-chrome-stable
```

### Download fails with 403?

The HLS token may have expired. Send the link again to get a fresh token.

### Permission denied?

Make sure bot.py is executable:
```bash
chmod +x bot.py
```

## 📝 Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| TELEGRAM_BOT_TOKEN | - | Your Telegram bot token (required) |
| TELEGRAM_USER_ID | - | Your Telegram user ID (required) |
| VIDEO_TIMEOUT | 1800 | Download timeout in seconds |
| MAX_VIDEO_SIZE | 50 | Max MB for direct Telegram send |
| CLEANUP_HOURS | 24 | Auto-delete files older than X hours |
| DOWNLOAD_DIR | /tmp/lulustream_downloads | Where to save videos |
| HEADLESS_BROWSER | true | Run browser in headless mode |
| BROWSER_TIMEOUT | 30 | Seconds to wait for player to load |

## 🔒 Security

- Only authorized Telegram user can use the bot
- Videos stored temporarily in `/tmp` (auto-cleared)
- No video files in GitHub repo
- Credentials in `.env` (not committed to repo)

## 📄 License

MIT License - Feel free to fork and modify

## 💬 Support

For issues or feature requests, open an issue on GitHub.

## ⭐ Credits

- Built with [python-telegram-bot](https://github.com/python-telegram-bot/python-telegram-bot)
- Uses [Selenium](https://www.selenium.dev/) for browser automation
- Uses [yt-dlp](https://github.com/yt-dlp/yt-dlp) for video downloads

---

**Happy downloading!** 🚀
