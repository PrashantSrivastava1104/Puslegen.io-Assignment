import trafilatura
import logging

logger = logging.getLogger(__name__)

class Parser:
    """
    Parses HTML content using Trafilatura to extract clean text.
    """
    @staticmethod
    def extract_content(url: str) -> str:
        """
        Fetches and extracts main content from a URL.
        """
        try:
            downloaded = trafilatura.fetch_url(url)
            if downloaded:
                result = trafilatura.extract(downloaded, include_comments=False, include_tables=True)
                if result:
                    return result
            
            # Fallback: BeautifulSoup text extraction (for some SPAs/older sites)
            logger.info(f"Trafilatura failed/empty for {url}, trying BeautifulSoup + Cloudscraper fallback.")
            import cloudscraper
            from bs4 import BeautifulSoup
            import re
            
            scraper = cloudscraper.create_scraper()
            resp = scraper.get(url, timeout=15)
            if resp.status_code == 200:
                soup = BeautifulSoup(resp.text, 'html.parser')
                
                # Remove junk
                for script in soup(["script", "style", "nav", "footer", "header", "aside"]):
                    script.decompose()
                
                # Get text
                text = soup.get_text(separator=' ', strip=True)
                
                # Cleaning
                text = re.sub(r'\s+', ' ', text).strip()
                
                if len(text) > 100: # Ensure we actually got something substantial
                    logger.info(f"BeautifulSoup fallback success: extracted {len(text)} chars")
                    return text
                else:
                    logger.warning(f"BeautifulSoup extracted content too short ({len(text)} chars).")
                    
                    # FINAL RESORT: If content is large (>10kb) but no text, it's likely an SPA with JSON data.
                    # We pass a chunk of the raw HTML/JS to Gemini and hope it can parse the JSON key/values.
                    if len(resp.text) > 10000:
                        logger.info("Content is large but no text found. Returning raw HTML start for AI analysis.")
                        # Return first 100k chars (enough for prompt context)
                        return "RAW_CONTENT:" + resp.text[:100000]
                    
                    logger.warning("Page is likely empty or blocked.")

            logger.warning(f"No content extracted for {url}")
            return ""
        except Exception as e:
            logger.error(f"Error parsing {url}: {e}")
            return ""

def parse_url(url: str) -> str:
    return Parser.extract_content(url)
