from typing import Tuple

import requests
from bs4 import BeautifulSoup


class ScrapingError(Exception):
    pass


def fetch_and_parse(url: str) -> Tuple[str, str]:
    """
    Fetch a page and return (raw_html, visible_text) for LLM input.
    """
    try:
        response = requests.get(url, timeout=15)
    except requests.RequestException as exc:
        raise ScrapingError(f"Failed to fetch URL: {exc}") from exc

    if response.status_code >= 400:
        raise ScrapingError(f"Failed to fetch URL, status code {response.status_code}")

    html = response.text
    soup = BeautifulSoup(html, "html.parser")

    # Remove script/style tags to reduce noise
    for tag in soup(["script", "style", "noscript"]):
        tag.decompose()

    text = " ".join(soup.stripped_strings)
    return html, text

