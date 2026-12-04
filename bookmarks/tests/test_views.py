from unittest.mock import patch

import pytest
from django.contrib.auth import get_user_model
from django.urls import reverse

from bookmarks.models import Bookmark, Tag

User = get_user_model()


@pytest.fixture
def owner(db):
    return User.objects.create_user(username="owner", password="pw12345!")


@pytest.fixture
def client_logged_in(client, owner):
    client.force_login(owner)
    return client


# --- User Story 1: Save a URL and have it auto-enriched (P1) ----------------


@pytest.mark.django_db
def test_add_bookmark_requires_login(client):
    resp = client.get(reverse("add_bookmark"))
    assert resp.status_code in (302, 301)  # redirected to login


@pytest.mark.django_db
def test_add_valid_url_creates_unread_bookmark(client_logged_in):
    with patch("bookmarks.views.fetch_metadata", return_value=(None, None, None)):
        resp = client_logged_in.post(
            reverse("add_bookmark"), {"url": "https://example.com/article"}
        )
    assert resp.status_code == 302
    b = Bookmark.objects.get()
    assert b.is_read is False
    assert b.is_archived is False
    assert b.url == "https://example.com/article"


@pytest.mark.django_db
def test_add_invalid_url_rejected_inline(client_logged_in):
    resp = client_logged_in.post(reverse("add_bookmark"), {"url": "not-a-url"})
    assert resp.status_code == 200  # re-rendered with form errors, no redirect
    assert Bookmark.objects.count() == 0


@pytest.mark.django_db
def test_add_bookmark_saved_even_when_metadata_fetch_fails(client_logged_in):
    with patch("bookmarks.views.fetch_metadata", return_value=(None, None, None)):
        resp = client_logged_in.post(
            reverse("add_bookmark"), {"url": "https://unreachable.example/x"}
        )
    assert resp.status_code == 302
    b = Bookmark.objects.get()
    assert b.display_title == "https://unreachable.example/x"


@pytest.mark.django_db
def test_add_duplicate_url_surfaces_existing(client_logged_in):
    with patch("bookmarks.views.fetch_metadata", return_value=(None, None, None)):
        client_logged_in.post(reverse("add_bookmark"), {"url": "https://example.com/dup/"})
        resp = client_logged_in.post(reverse("add_bookmark"), {"url": "https://example.com/dup"})
    assert Bookmark.objects.count() == 1
    assert resp.status_code == 302


# --- User Story 2: tags & collections (P2) ----------------------------------


@pytest.mark.django_db
def test_add_bookmark_with_tags_and_collection(client_logged_in):
    with patch("bookmarks.views.fetch_metadata", return_value=(None, None, None)):
        client_logged_in.post(
            reverse("add_bookmark"),
            {
                "url": "https://example.com/work",
                "tags": "work, python",
                "collection_name": "Reading",
            },
        )
    b = Bookmark.objects.get()
    assert set(b.tags.values_list("name", flat=True)) == {"work", "python"}
    assert b.collection.name == "Reading"


@pytest.mark.django_db
def test_filter_by_tag_and_collection(client_logged_in):
    with patch("bookmarks.views.fetch_metadata", return_value=(None, None, None)):
        client_logged_in.post(
            reverse("add_bookmark"),
            {"url": "https://a.example/1", "tags": "work", "collection_name": "Reading"},
        )
        client_logged_in.post(
            reverse("add_bookmark"), {"url": "https://a.example/2", "tags": "personal"}
        )

    resp = client_logged_in.get(reverse("bookmark_list"), {"filter": "all", "tag": "work"})
    assert len(resp.context["bookmarks"]) == 1
    assert resp.context["bookmarks"][0].url == "https://a.example/1"

    resp = client_logged_in.get(
        reverse("bookmark_list"), {"filter": "all", "collection": "Reading"}
    )
    assert len(resp.context["bookmarks"]) == 1


# --- User Story 3: read/archive/favorite state (P2) -------------------------


@pytest.mark.django_db
def test_toggle_read_hides_from_default_unread_view(client_logged_in):
    b = Bookmark.objects.create(url="https://example.com/r")
    client_logged_in.post(reverse("toggle_read", args=[b.pk]))
    b.refresh_from_db()
    assert b.is_read is True

    resp = client_logged_in.get(reverse("bookmark_list"))  # default filter=unread
    assert b not in resp.context["bookmarks"]

    resp = client_logged_in.get(reverse("bookmark_list"), {"filter": "read"})
    assert list(resp.context["bookmarks"]) == [b]


@pytest.mark.django_db
def test_archive_hides_but_does_not_delete(client_logged_in):
    b = Bookmark.objects.create(url="https://example.com/arch")
    client_logged_in.post(reverse("toggle_archive", args=[b.pk]))
    b.refresh_from_db()
    assert b.is_archived is True
    assert Bookmark.objects.filter(pk=b.pk).exists()

    resp = client_logged_in.get(reverse("bookmark_list"), {"filter": "archived"})
    assert list(resp.context["bookmarks"]) == [b]


@pytest.mark.django_db
def test_star_and_unstar_favorite_view(client_logged_in):
    b = Bookmark.objects.create(url="https://example.com/fav")
    client_logged_in.post(reverse("toggle_favorite", args=[b.pk]))
    resp = client_logged_in.get(reverse("bookmark_list"), {"filter": "favorites"})
    assert list(resp.context["bookmarks"]) == [b]

    client_logged_in.post(reverse("toggle_favorite", args=[b.pk]))
    resp = client_logged_in.get(reverse("bookmark_list"), {"filter": "favorites"})
    assert list(resp.context["bookmarks"]) == []


@pytest.mark.django_db
def test_delete_requires_post_confirmation(client_logged_in):
    b = Bookmark.objects.create(url="https://example.com/del")
    resp = client_logged_in.get(reverse("delete_bookmark", args=[b.pk]))
    assert resp.status_code == 200
    assert Bookmark.objects.filter(pk=b.pk).exists()

    client_logged_in.post(reverse("delete_bookmark", args=[b.pk]))
    assert not Bookmark.objects.filter(pk=b.pk).exists()


# --- User Story 4: search + combined filters (P3) ---------------------------


@pytest.mark.django_db
def test_search_matches_title_description_url(client_logged_in):
    b1 = Bookmark.objects.create(url="https://example.com/x", title="Django tips")
    Bookmark.objects.create(url="https://example.com/y", title="Cooking recipes")

    resp = client_logged_in.get(reverse("bookmark_list"), {"filter": "all", "q": "django"})
    assert list(resp.context["bookmarks"]) == [b1]


@pytest.mark.django_db
def test_search_combined_with_tag_filter(client_logged_in):
    b1 = Bookmark.objects.create(url="https://example.com/x", title="Django tips")
    b1.tags.add(Tag.objects.create(name="work"))
    Bookmark.objects.create(url="https://example.com/y", title="Django recipes")

    resp = client_logged_in.get(
        reverse("bookmark_list"), {"filter": "all", "q": "django", "tag": "work"}
    )
    assert list(resp.context["bookmarks"]) == [b1]


@pytest.mark.django_db
def test_no_match_shows_empty_state(client_logged_in):
    Bookmark.objects.create(url="https://example.com/x", title="Something")
    resp = client_logged_in.get(reverse("bookmark_list"), {"filter": "all", "q": "zzz-nomatch"})
    assert resp.context["is_empty"] is True
    assert b"No bookmarks match" in resp.content
