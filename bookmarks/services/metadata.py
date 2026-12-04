"""Page-metadata enrichment service (FR-003, FR-004, plan.md Constraints).

Fetches a URL with a short timeout and extracts title / meta description /
favicon from the HTML <head>. ANY failure (network error, timeout,
non-HTML content, missing tags) returns (None, None, None) rather than
raising — the caller (views.add_bookmark) must never let enrichment
failure block or fail the save itself (constitution Principle IV keeps
this synchronous-with-timeout instead of a background queue).
"""

from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup

DEFAULT_TIMEOUT = 3
USER_AGENT = (
    "Mozilla/5.0 (compatible; BookmarksManagerBot/1.0; "
    "+https://github.com/kraisit74/github-spec-kit-demo)"
)


def fetch_metadata(url: str, timeout: int = DEFAULT_TIMEOUT):
    """Return (title, description, favicon_url) best-effort, never raises."""
    try:
        resp = requests.get(
            url,
            timeout=timeout,
            headers={"User-Agent": USER_AGENT},
            allow_redirects=True,
        )
        content_type = resp.headers.get("Content-Type", "")
        if "html" not in content_type.lower():
            return None, None, None
        resp.raise_for_status()
    except requests.RequestException:
        return None, None, None

    try:
        soup = BeautifulSoup(resp.text, "html.parser")
    except Exception:
        return None, None, None

    title = None
    if soup.title and soup.title.string:
        title = soup.title.string.strip()[:512] or None

    description = None
    meta_desc = soup.find("meta", attrs={"name": "description"}) or soup.find(
        "meta", attrs={"property": "og:description"}
    )
    if meta_desc and meta_desc.get("content"):
        description = meta_desc["content"].strip()

    favicon_url = None
    icon_link = soup.find("link", rel=lambda v: v and "icon" in v.lower())
    if icon_link and icon_link.get("href"):
        favicon_url = urljoin(resp.url, icon_link["href"])
    else:
        favicon_url = urljoin(resp.url, "/favicon.ico")

    return title, description, favicon_url
