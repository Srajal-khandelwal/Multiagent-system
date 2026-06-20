import logging

import requests
from bs4 import BeautifulSoup
from langchain.tools import tool

from src.config import settings

logger = logging.getLogger("research.scraper")

# Cap how many bytes we pull so a huge/streaming page can't exhaust memory.
_MAX_DOWNLOAD_BYTES = 2_000_000  # ~2 MB


@tool
def scrape_url(url: str) -> str:
    """Scrape and return clean text content from a given URL for deeper reading."""
    if not url or not url.lower().startswith(("http://", "https://")):
        return "Could not scrape URL: invalid or missing URL."

    try:
        resp = requests.get(
            url,
            timeout=settings.scrape_timeout,
            headers={"User-Agent": "Mozilla/5.0"},
            stream=True,
        )
        resp.raise_for_status()

        content_type = resp.headers.get("Content-Type", "")
        if "html" not in content_type and "text" not in content_type:
            return f"Could not scrape URL: unsupported content type '{content_type}'."

        # Bounded read to avoid pulling an unbounded payload.
        raw = resp.raw.read(_MAX_DOWNLOAD_BYTES, decode_content=True)
        html = raw.decode(resp.encoding or "utf-8", errors="replace")

        soup = BeautifulSoup(html, "html.parser")
        for tag in soup(["script", "style", "nav", "footer"]):
            tag.decompose()
        return soup.get_text(separator=" ", strip=True)[: settings.scrape_max_chars]

    except requests.exceptions.Timeout:
        logger.warning("Scrape timed out for %s", url)
        return "Could not scrape URL: request timed out."
    except requests.exceptions.RequestException as exc:
        logger.warning("Scrape failed for %s: %s", url, exc)
        return f"Could not scrape URL: {exc}"
    except Exception as exc:  # noqa: BLE001 - tool must always return a string
        logger.exception("Unexpected scrape error for %s", url)
        return f"Could not scrape URL: {exc}"
