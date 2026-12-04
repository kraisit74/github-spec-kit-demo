from unittest.mock import Mock, patch

import requests

from bookmarks.services.metadata import fetch_metadata

HTML_OK = """
<html><head>
<title>  Example Title  </title>
<meta name="description" content="An example description.">
<link rel="icon" href="/static/favicon.png">
</head><body></body></html>
"""


def _mock_response(text="", content_type="text/html", status=200, url="https://example.com/a"):
    resp = Mock()
    resp.text = text
    resp.headers = {"Content-Type": content_type}
    resp.status_code = status
    resp.url = url
    resp.raise_for_status = Mock()
    if status >= 400:
        resp.raise_for_status.side_effect = requests.HTTPError("error")
    return resp


def test_fetch_metadata_success():
    with patch("bookmarks.services.metadata.requests.get", return_value=_mock_response(HTML_OK)):
        title, description, favicon = fetch_metadata("https://example.com/a")
    assert title == "Example Title"
    assert description == "An example description."
    assert favicon == "https://example.com/static/favicon.png"


def test_fetch_metadata_timeout_falls_back_to_none():
    with patch("bookmarks.services.metadata.requests.get", side_effect=requests.Timeout):
        title, description, favicon = fetch_metadata("https://unreachable.example")
    assert (title, description, favicon) == (None, None, None)


def test_fetch_metadata_non_html_falls_back_to_none():
    with patch(
        "bookmarks.services.metadata.requests.get",
        return_value=_mock_response("", content_type="application/pdf"),
    ):
        title, description, favicon = fetch_metadata("https://example.com/file.pdf")
    assert (title, description, favicon) == (None, None, None)


def test_fetch_metadata_connection_error_falls_back_to_none():
    with patch(
        "bookmarks.services.metadata.requests.get",
        side_effect=requests.ConnectionError,
    ):
        title, description, favicon = fetch_metadata("https://down.example")
    assert (title, description, favicon) == (None, None, None)
