"""Web news and article text extractor using BeautifulSoup and Readability heuristics."""

import re
from typing import Dict, Any
from urllib.parse import urlparse
import requests
from bs4 import BeautifulSoup

from backend.app.input_handlers.base import BaseInputHandler
from backend.app.preprocessing.sentence_segmenter import segment_sentences
from backend.app.preprocessing.cleaner import clean_text
from backend.app.core.logging import logger


class ArticleHandler(BaseInputHandler):
    """Fetches and extracts clean article content and metadata from web URLs."""

    HEADERS = {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
            "(KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36"
        ),
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        "Accept-Language": "en-US,en;q=0.5",
    }

    def _validate_url(self, url: str) -> bool:
        """Validates URL structure."""
        try:
            result = urlparse(url)
            return all([result.scheme in ("http", "https"), result.netloc])
        except Exception:
            return False

    def extract_text(self, source: str, **kwargs) -> Dict[str, Any]:
        """
        Fetches web page HTML and parses readable article body.
        """
        url = source.strip()
        if not self._validate_url(url):
            return {
                "text": "",
                "word_count": 0,
                "sentence_count": 0,
                "metadata": {},
                "success": False,
                "error_message": "Invalid URL format. Please provide a valid http:// or https:// web link.",
            }

        try:
            response = requests.get(url, headers=self.HEADERS, timeout=12)
            if response.status_code == 403:
                return {
                    "text": "",
                    "word_count": 0,
                    "sentence_count": 0,
                    "metadata": {"status_code": 403},
                    "success": False,
                    "error_message": "Access forbidden (HTTP 403). The website is blocking automated readers or requires a paywall subscription.",
                }
            if response.status_code == 404:
                return {
                    "text": "",
                    "word_count": 0,
                    "sentence_count": 0,
                    "metadata": {"status_code": 404},
                    "success": False,
                    "error_message": "Article not found (HTTP 404). Please check the link.",
                }
            response.raise_for_status()

        except requests.exceptions.Timeout:
            return {
                "text": "",
                "word_count": 0,
                "sentence_count": 0,
                "metadata": {},
                "success": False,
                "error_message": "Connection timed out while trying to reach the article URL.",
            }
        except requests.exceptions.RequestException as e:
            return {
                "text": "",
                "word_count": 0,
                "sentence_count": 0,
                "metadata": {},
                "success": False,
                "error_message": f"Network request failed: {str(e)}",
            }

        # Parsing HTML
        try:
            soup = BeautifulSoup(response.text, "html.parser")

            # Extract Title
            title = ""
            og_title = soup.find("meta", property="og:title")
            if og_title and og_title.get("content"):
                title = og_title["content"].strip()
            elif soup.title and soup.title.string:
                title = soup.title.string.strip()
            elif soup.find("h1"):
                title = soup.find("h1").get_text().strip()

            # Remove unwanted elements
            unwanted_tags = [
                "script", "style", "nav", "header", "footer", "aside",
                "form", "noscript", "svg", "button", "iframe", "menu"
            ]
            for tag in soup(unwanted_tags):
                tag.decompose()

            # Target article container or main container
            article_container = soup.find("article") or soup.find("main") or soup.find("div", class_=re.compile(r"article|content|post|story", re.I))

            target_soup = article_container if article_container else soup

            # Collect paragraphs with substantial content
            paragraphs = []
            for p in target_soup.find_all("p"):
                p_text = p.get_text().strip()
                # Exclude cookie notices, share buttons, or single-word fragments
                if len(p_text.split()) > 4 and not re.search(r"cookie|subscribe|sign in|copyright|terms of use", p_text, re.I):
                    paragraphs.append(p_text)

            combined_text = "\n\n".join(paragraphs)
            cleaned = clean_text(combined_text)
            words = cleaned.split()
            sentences = segment_sentences(cleaned)

            if len(words) < 15:
                return {
                    "text": "",
                    "word_count": 0,
                    "sentence_count": 0,
                    "metadata": {"title": title, "url": url},
                    "success": False,
                    "error_message": (
                        "Could not extract sufficient article text. "
                        "The page might be dynamically rendered via JavaScript or requires a login."
                    ),
                }

            metadata = {
                "title": title,
                "url": url,
                "domain": urlparse(url).netloc,
                "char_count": len(cleaned),
            }

            return {
                "text": cleaned,
                "word_count": len(words),
                "sentence_count": len(sentences),
                "metadata": metadata,
                "success": True,
                "error_message": None,
            }

        except Exception as e:
            return {
                "text": "",
                "word_count": 0,
                "sentence_count": 0,
                "metadata": {"url": url},
                "success": False,
                "error_message": f"Failed to parse article content: {str(e)}",
            }
