import pytest

from bookmarks.models import Bookmark, normalize_url


def test_normalize_url_strips_trailing_slash_and_fragment():
    assert normalize_url("https://Example.com/path/") == "https://example.com/path"
    assert normalize_url("https://example.com/path#section") == "https://example.com/path"
    assert normalize_url("https://example.com/path?x=1") == "https://example.com/path"


@pytest.mark.django_db
def test_duplicate_bookmark_detected_by_normalized_url():
    Bookmark.objects.create(url="https://example.com/a/")
    with pytest.raises(Exception):
        # unique constraint on url_normalized should reject a second row
        Bookmark.objects.create(url="https://example.com/a")


@pytest.mark.django_db
def test_display_title_falls_back_to_url():
    b = Bookmark.objects.create(url="https://example.com/a")
    assert b.display_title == "https://example.com/a"
    b.title = "A title"
    assert b.display_title == "A title"
