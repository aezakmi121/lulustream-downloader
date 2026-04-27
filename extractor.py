"""
Extract Lulustream embed links from webpage meta tags
"""

import requests
import re
from bs4 import BeautifulSoup
import logging

logger = logging.getLogger(__name__)

def extract_lulu_link(url: str) -> str:
    """
    Extract Lulustream embed link from page meta tags
    
    Looks for: <meta itemprop="embedURL" content="https://luluvdo.com/...">
    
    Args:
        url: The webpage URL to extract from
        
    Returns:
        str: The extracted luluvdo.com link or None if not found
    """
    try:
        logger.info(f"Fetching page: {url}")
        
        # Fetch the page with headers to avoid blocking
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
        
        logger.info(f"Page fetched successfully (Status: {response.status_code})")
        
        # Parse HTML
        soup = BeautifulSoup(response.content, 'html.parser')
        
        # Method 1: Find meta tag with itemprop="embedURL"
        embed_meta = soup.find('meta', {'itemprop': 'embedURL'})
        if embed_meta and embed_meta.get('content'):
            lulu_link = embed_meta['content']
            if 'luluvdo.com' in lulu_link:
                logger.info(f"Found Lulustream link via meta tag: {lulu_link}")
                return lulu_link
        
        # Method 2: Search for luluvdo.com in all meta tags
        for meta in soup.find_all('meta'):
            content = meta.get('content', '')
            if 'luluvdo.com' in content:
                logger.info(f"Found Lulustream link in meta content: {content}")
                return content
        
        # Method 3: Search for luluvdo.com in iframe src
        for iframe in soup.find_all('iframe'):
            src = iframe.get('src', '')
            if 'luluvdo.com' in src:
                logger.info(f"Found Lulustream link in iframe: {src}")
                return src
        
        # Method 4: Use regex to find any luluvdo.com URL
        pattern = r'https?://luluvdo\.com/e/[a-zA-Z0-9]+'
        matches = re.findall(pattern, response.text)
        if matches:
            lulu_link = matches[0]
            logger.info(f"Found Lulustream link via regex: {lulu_link}")
            return lulu_link
        
        logger.warning(f"No Lulustream link found on page: {url}")
        return None
        
    except requests.exceptions.RequestException as e:
        logger.error(f"Error fetching page: {str(e)}")
        return None
    except Exception as e:
        logger.error(f"Error extracting link: {str(e)}")
        return None
