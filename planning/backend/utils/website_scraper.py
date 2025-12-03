"""
Website scraping utility for analyzing company websites
"""
import requests
from bs4 import BeautifulSoup
from typing import Optional


async def scrape_website(url: str) -> Optional[str]:
    """
    Scrape a website and extract text content

    Args:
        url: Website URL to scrape

    Returns:
        Cleaned text content from the website, or None if scraping fails
    """
    try:
        # Fetch the website
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()

        # Parse HTML
        soup = BeautifulSoup(response.content, 'html.parser')

        # Remove script and style elements
        for script in soup(["script", "style", "nav", "footer", "header"]):
            script.decompose()

        # Get text content
        text = soup.get_text()

        # Clean up text - remove extra whitespace
        lines = (line.strip() for line in text.splitlines())
        chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
        text = ' '.join(chunk for chunk in chunks if chunk)

        # Limit text length (take first 3000 characters to avoid token limits)
        text = text[:3000]

        return text

    except requests.RequestException as e:
        print(f"Failed to fetch website: {str(e)}")
        return None
    except Exception as e:
        print(f"Failed to scrape website: {str(e)}")
        return None
