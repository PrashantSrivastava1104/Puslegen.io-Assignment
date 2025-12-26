from urllib.parse import urlparse
import requests

def validate_url(url: str) -> bool:
    """
    Validates if a URL is well-formed and reachable.
    """
    try:
        result = urlparse(url)
        if not all([result.scheme, result.netloc]):
            return False
        
        # Check if reachable
        # Use GET with stream=True instead of HEAD (some servers block HEAD)
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        }
        
        try:
            response = requests.get(url, headers=headers, stream=True, timeout=10)
            # Relaxed Validation: If we get a response, the URL exists.
            # Even 403 (Forbidden) or 401 (Unauthorized) means the server is there.
            # We let the crawler try its luck with its own headers/logic.
            return True
        except requests.exceptions.RequestException as e:
            # Only return False if DNS/Connection fails entirely
            print(f"Validation Connection Error for {url}: {e}")
            return False
            
    except Exception as e:
        print(f"Validation failed for {url}: {e}")
        return False
