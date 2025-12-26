import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse
import logging
import logging
import time
from typing import Set, List
import cloudscraper

# Configure logger
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class Spider:
    """
    Recursive crawler to find documentation pages within the same domain.
    """
    def __init__(self, start_url: str, max_depth: int = 2, max_pages: int = 10):
        self.start_url = start_url
        self.domain = urlparse(start_url).netloc
        self.max_depth = max_depth
        self.max_pages = max_pages
        self.visited: Set[str] = set()
        self.found_links: Set[str] = set()
        
        # Initialize Cloudscraper to bypass Cloudflare/WAF
        self.scraper = cloudscraper.create_scraper()

    def crawl(self, url: str = None, depth: int = 0) -> List[str]:
        """
        Recursively crawls pages to find internal links.
        """
        if url is None:
            url = self.start_url

        # Check limits
        if depth > self.max_depth:
            return []
        
        if len(self.visited) >= self.max_pages:
            logger.info(f"Max pages ({self.max_pages}) limit reached. Stopping crawl.")
            return []

        if url in self.visited:
            return []

        self.visited.add(url)
        self.found_links.add(url)
        
        # Rate Limiting: Reduced to 0.5s for better UX while still being polite
        time.sleep(0.5)
        logger.info(f"Crawling: {url} (Depth: {depth}) | Total Visited: {len(self.visited)}")

        try:
            # Use cloudscraper to fetch
            response = self.scraper.get(url, timeout=10)
            if response.status_code != 200:
                logger.warning(f"Failed to fetch {url}: Status {response.status_code}")
                return []
            
            # Simple content type check
            content_type = response.headers.get('Content-Type', '')
            if 'text/html' not in content_type:
                logger.info(f"Skipping non-HTML content: {url}")
                return []

            soup = BeautifulSoup(response.text, 'html.parser')
            
            # Find all links
            raw_links = []
            a_tags = soup.find_all('a', href=True)
            logger.info(f"Page {url} has {len(a_tags)} links.")
            
            # Fallback: Regex for links if BS4 fails (common in SPAs/JSON blobs)
            if len(a_tags) == 0 and len(response.text) > 10000:
                 logger.info("No <a> tags found. Attempting Regex link extraction from raw content...")
                 import re
                 regex_links = re.findall(r'(https?://[^\s"\'<>]+)', response.text)
                 logger.info(f"Regex found {len(regex_links)} potential URLs")
                 raw_links = regex_links
            else:
                 for link in a_tags:
                    raw_links.append(link['href'])

            # Process raw links into validated full URLs
            valid_links = []
            for href in raw_links:
                full_url = urljoin(url, href)
                parsed_url = urlparse(full_url)
                
                # Clean URL (remove fragments)
                full_url = full_url.split('#')[0]

                # Strict Logic: Same domain or subdomain
                is_same_domain = (parsed_url.netloc == self.domain or 
                                  parsed_url.netloc == f"www.{self.domain}" or 
                                  self.domain == f"www.{parsed_url.netloc}")

                if (is_same_domain and 
                    parsed_url.scheme in ['http', 'https'] and 
                    full_url not in self.visited):
                    
                    # Filter out common non-content pages
                    skip_keywords = ['login', 'signup', 'signin', 'register', 'javascript:', 'mailto:']
                    if any(kw in full_url.lower() for kw in skip_keywords):
                        continue
                    
                    # Filter out non-documentation file types (CRITICAL for speed)
                    skip_extensions = ['.js', '.css', '.pdf', '.jpg', '.png', '.gif', '.svg', '.woff', '.ttf', '.mp4', '.zip']
                    url_lower = full_url.lower()
                    skip_file = False
                    for ext in skip_extensions:
                        if url_lower.endswith(ext):
                            skip_file = True
                            break
                    if skip_file:
                        continue

                    valid_links.append(full_url)
            
            logger.info(f"Found {len(valid_links)} valid internal links on {url}")
            
            # Recurse
            for link in valid_links:
                if len(self.visited) >= self.max_pages:
                    break
                self.crawl(link, depth + 1)

        except Exception as e:
            logger.error(f"Error crawling {url}: {e}")

        return list(self.found_links)

def crawl_website(url: str, max_depth: int = 2) -> List[str]:
    # Optimized for demo: 10 pages max for <15 second results
    spider = Spider(url, max_depth, max_pages=10)
    return spider.crawl()
