"""
Video downloader module using Selenium and yt-dlp
"""

import os
import subprocess
import logging
import time
from pathlib import Path
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException
from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger(__name__)

class LuluStreamDownloader:
    def __init__(self):
        self.download_dir = os.getenv('DOWNLOAD_DIR', '/tmp/lulustream_downloads')
        self.browser_timeout = int(os.getenv('BROWSER_TIMEOUT', 30))
        
        # Create download directory if it doesn't exist
        Path(self.download_dir).mkdir(parents=True, exist_ok=True)
        logger.info(f"Download directory: {self.download_dir}")
    
    def get_hls_url(self, lulu_link: str) -> str:
        """
        Extract HLS URL from Lulustream player using Selenium
        
        Args:
            lulu_link: The luluvdo.com link
            
        Returns:
            str: The HLS master.m3u8 URL or None if extraction failed
        """
        driver = None
        try:
            logger.info(f"Opening Lulustream link: {lulu_link}")
            
            # Setup Chrome options
            chrome_options = Options()
            chrome_options.add_argument('--headless')  # Run in background
            chrome_options.add_argument('--no-sandbox')
            chrome_options.add_argument('--disable-dev-shm-usage')
            chrome_options.add_argument('--disable-blink-features=AutomationControlled')
            chrome_options.add_argument('user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36')
            
            # Initialize driver
            logger.info("Initializing Chrome browser...")
            driver = webdriver.Chrome(options=chrome_options)
            
            # Open the page
            driver.get(lulu_link)
            logger.info("Page loaded, waiting for player...")
            
            # Wait for player to load
            wait = WebDriverWait(driver, self.browser_timeout)
            wait.until(EC.presence_of_element_by_id('vplayer'))
            logger.info("Player element found")
            
            # Wait a bit more for JW Player to initialize
            time.sleep(3)
            
            # Execute JavaScript to get the HLS URL
            logger.info("Extracting HLS URL from JW Player...")
            script = """
            try {
                var playlist = jwplayer().getPlaylist();
                if (playlist && playlist.length > 0) {
                    return playlist[0].file;
                }
                return null;
            } catch(e) {
                return null;
            }
            """
            
            hls_url = driver.execute_script(script)
            
            if hls_url:
                logger.info(f"Successfully extracted HLS URL")
                return hls_url
            else:
                logger.error("Failed to extract HLS URL from player")
                return None
                
        except TimeoutException:
            logger.error(f"Timeout waiting for player to load")
            return None
        except NoSuchElementException:
            logger.error("Player element not found on page")
            return None
        except Exception as e:
            logger.error(f"Error extracting HLS URL: {str(e)}")
            return None
        finally:
            if driver:
                driver.quit()
                logger.info("Browser closed")
    
    def download_video(self, hls_url: str) -> str:
        """
        Download video using yt-dlp
        
        Args:
            hls_url: The HLS master.m3u8 URL
            
        Returns:
            str: Path to downloaded video file or None if failed
        """
        try:
            # Generate output filename
            timestamp = int(time.time())
            output_file = os.path.join(self.download_dir, f'video_{timestamp}.mp4')
            
            logger.info(f"Starting video download...")
            logger.info(f"HLS URL: {hls_url[:80]}...")
            logger.info(f"Output: {output_file}")
            
            # Build yt-dlp command
            cmd = [
                'yt-dlp',
                '--no-warnings',
                '-f', 'best',
                '-o', output_file,
                hls_url
            ]
            
            # Run download
            logger.info(f"Running command: {' '.join(cmd[:3])}...")
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=3600)
            
            if result.returncode == 0:
                # Check if file was created
                if os.path.exists(output_file) and os.path.getsize(output_file) > 0:
                    file_size_mb = os.path.getsize(output_file) / (1024 * 1024)
                    logger.info(f"✅ Video downloaded successfully: {file_size_mb:.2f} MB")
                    return output_file
                else:
                    logger.error("Download completed but file not found or empty")
                    return None
            else:
                logger.error(f"Download failed with return code {result.returncode}")
                logger.error(f"stderr: {result.stderr}")
                return None
                
        except subprocess.TimeoutExpired:
            logger.error("Download timeout (>1 hour)")
            return None
        except Exception as e:
            logger.error(f"Error during download: {str(e)}")
            return None
    
    def cleanup_old_files(self, hours=24):
        """
        Delete files older than specified hours
        
        Args:
            hours: Delete files older than this many hours
        """
        try:
            logger.info(f"Cleaning up files older than {hours} hours...")
            current_time = time.time()
            cutoff_time = current_time - (hours * 3600)
            
            deleted_count = 0
            for filename in os.listdir(self.download_dir):
                filepath = os.path.join(self.download_dir, filename)
                if os.path.isfile(filepath):
                    file_time = os.path.getmtime(filepath)
                    if file_time < cutoff_time:
                        try:
                            os.remove(filepath)
                            deleted_count += 1
                            logger.info(f"Deleted: {filename}")
                        except Exception as e:
                            logger.warning(f"Could not delete {filename}: {str(e)}")
            
            logger.info(f"Cleanup complete. Deleted {deleted_count} files")
            
        except Exception as e:
            logger.error(f"Error during cleanup: {str(e)}")
