#!/usr/bin/env python3
"""
LuluStream Downloader Telegram Bot
Downloads videos from any site with embedded Lulustream player
"""

import logging
import os
from dotenv import load_dotenv
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
from downloader import LuluStreamDownloader
from extractor import extract_lulu_link
import traceback

# Load environment variables
load_dotenv()

# Setup logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Configuration
BOT_TOKEN = os.getenv('TELEGRAM_BOT_TOKEN')
AUTHORIZED_USER = int(os.getenv('TELEGRAM_USER_ID'))
MAX_VIDEO_SIZE = int(os.getenv('MAX_VIDEO_SIZE', 50))

class LuluStreamBot:
    def __init__(self):
        self.downloader = LuluStreamDownloader()
        self.app = Application.builder().token(BOT_TOKEN).build()
        self.setup_handlers()

    def setup_handlers(self):
        """Setup command and message handlers"""
        self.app.add_handler(CommandHandler("start", self.start))
        self.app.add_handler(CommandHandler("help", self.help_command))
        self.app.add_handler(CommandHandler("status", self.status_command))
        self.app.add_handler(CommandHandler("download", self.download_command))
        self.app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, self.handle_message))

    async def start(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        """Start command handler"""
        if update.effective_user.id != AUTHORIZED_USER:
            await update.message.reply_text("❌ Unauthorized access")
            return
        
        welcome_msg = """
🎥 **LuluStream Video Downloader Bot**

Welcome! I can download videos from any website with embedded Lulustream player.

**Commands:**
/download `<url>` - Download video from Lulustream-embedded site
/help - Show detailed usage
/status - Check bot status

**Examples:**
/download https://gulabihub.com/aditi-mistry-latest-video-full-premium-live/
/download https://example.com/video-page

Send me any link and I'll extract and download the video! 🚀
        """
        await update.message.reply_text(welcome_msg, parse_mode='Markdown')

    async def help_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        """Help command"""
        if update.effective_user.id != AUTHORIZED_USER:
            await update.message.reply_text("❌ Unauthorized access")
            return
        
        help_msg = """
📖 **How to Use:**

1. Send any URL that has embedded Lulustream video
2. Bot will automatically:
   - Extract the page
   - Find the embedded Lulustream link
   - Open the video player
   - Get the HLS stream URL
   - Download the video
   - Send it to you

**Supported Formats:**
- Videos from Lulustream-embedded sites
- Any site with: `<meta itemprop="embedURL" content="https://luluvdo.com/..."`

**File Size Limits:**
- < 50MB: Direct video file in Telegram
- > 50MB: Download link + storage location

**Example:**
`/download https://gulabihub.com/aditi-mistry-latest-video-full-premium-live/`

⏱️ Typical download time: 5-15 minutes depending on video length
        """
        await update.message.reply_text(help_msg, parse_mode='Markdown')

    async def status_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        """Status command"""
        if update.effective_user.id != AUTHORIZED_USER:
            await update.message.reply_text("❌ Unauthorized access")
            return
        
        status_msg = """
✅ **Bot Status: ONLINE**

- Browser: Ready
- Download Engine: yt-dlp
- Storage: Temporary (/tmp)
- Max Video Size: 50 MB
- Auto-cleanup: 24 hours
        """
        await update.message.reply_text(status_msg, parse_mode='Markdown')

    async def download_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        """Handle /download command"""
        if update.effective_user.id != AUTHORIZED_USER:
            await update.message.reply_text("❌ Unauthorized access")
            return
        
        if not context.args:
            await update.message.reply_text("❌ Please provide a URL\n\nUsage: `/download <url>`", parse_mode='Markdown')
            return
        
        url = context.args[0]
        await self.process_download(update, url)

    async def handle_message(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        """Handle regular messages that look like URLs"""
        if update.effective_user.id != AUTHORIZED_USER:
            await update.message.reply_text("❌ Unauthorized access")
            return
        
        text = update.message.text
        
        # Check if message looks like a URL
        if text.startswith('http://') or text.startswith('https://'):
            await self.process_download(update, text)
        else:
            await update.message.reply_text(
                "Send me a URL to download from or use `/download <url>`",
                parse_mode='Markdown'
            )

    async def process_download(self, update: Update, url: str) -> None:
        """Process the download"""
        try:
            # Validate URL
            if not url.startswith(('http://', 'https://')):
                await update.message.reply_text("❌ Invalid URL format")
                return
            
            # Send processing message
            msg = await update.message.reply_text("⏳ Starting download process...\n\n1️⃣ Extracting Lulustream link...")
            
            logger.info(f"Processing download for URL: {url}")
            
            # Step 1: Extract Lulustream link
            logger.info("Step 1: Extracting Lulustream link from meta tags...")
            await msg.edit_text("⏳ Processing...\n\n1️⃣ Extracting Lulustream link...")
            
            lulu_link = extract_lulu_link(url)
            if not lulu_link:
                await msg.edit_text("❌ Could not find embedded Lulustream video on this page")
                logger.error(f"Failed to extract Lulustream link from {url}")
                return
            
            logger.info(f"Extracted Lulustream link: {lulu_link}")
            
            # Step 2: Get HLS URL
            logger.info("Step 2: Opening player and extracting HLS URL...")
            await msg.edit_text("⏳ Processing...\n\n1️⃣ Extracting Lulustream link...\n2️⃣ Opening video player...")
            
            hls_url = self.downloader.get_hls_url(lulu_link)
            if not hls_url:
                await msg.edit_text("❌ Could not extract video URL from player")
                logger.error(f"Failed to extract HLS URL from {lulu_link}")
                return
            
            logger.info(f"Extracted HLS URL: {hls_url}")
            
            # Step 3: Download video
            logger.info("Step 3: Downloading video with yt-dlp...")
            await msg.edit_text("⏳ Processing...\n\n1️⃣ Extracting Lulustream link...\n2️⃣ Opening video player...\n3️⃣ Downloading video...")
            
            video_path = self.downloader.download_video(hls_url)
            if not video_path:
                await msg.edit_text("❌ Failed to download video")
                logger.error("Video download failed")
                return
            
            logger.info(f"Video downloaded to: {video_path}")
            
            # Step 4: Send to user
            logger.info("Step 4: Sending video to Telegram...")
            await msg.edit_text("⏳ Processing...\n\n1️⃣ Extracting Lulustream link...\n2️⃣ Opening video player...\n3️⃣ Downloading video...\n4️⃣ Sending to Telegram...")
            
            # Get file size
            file_size_mb = os.path.getsize(video_path) / (1024 * 1024)
            
            if file_size_mb < MAX_VIDEO_SIZE:
                # Send as file
                logger.info(f"Sending video file ({file_size_mb:.2f} MB)...")
                with open(video_path, 'rb') as video_file:
                    await update.message.reply_video(
                        video=video_file,
                        caption=f"✅ Download Complete!\n\n📊 Size: {file_size_mb:.2f} MB\n🗑️ File will auto-delete in 24 hours",
                        timeout=300
                    )
                await msg.delete()
            else:
                # Send as link
                logger.info(f"Video too large ({file_size_mb:.2f} MB), sending download link...")
                await msg.edit_text(
                    f"✅ Download Complete!\n\n"
                    f"📊 Size: {file_size_mb:.2f} MB (too large for direct upload)\n\n"
                    f"📁 File Location: `{video_path}`\n\n"
                    f"🗑️ Auto-deletes in 24 hours\n\n"
                    f"💡 Copy the path above and download from VPS",
                    parse_mode='Markdown'
                )
            
            logger.info("Download process completed successfully")
            
        except Exception as e:
            logger.error(f"Error during download: {str(e)}")
            logger.error(traceback.format_exc())
            await update.message.reply_text(
                f"❌ Error: {str(e)}\n\nPlease try again or check the bot logs"
            )

    def run(self):
        """Start the bot"""
        logger.info("🤖 Starting LuluStream Downloader Bot...")
        logger.info(f"Authorized User ID: {AUTHORIZED_USER}")
        self.app.run_polling()

if __name__ == '__main__':
    bot = LuluStreamBot()
    bot.run()
