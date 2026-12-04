from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.decorators.http import require_POST

from .forms import AddBookmarkForm
from .models import Bookmark, Collection, Tag, normalize_url
from .services.metadata import fetch_metadata

VALID_FILTERS = {"unread", "all", "read", "archived", "favorites"}


@login_required
def bookmark_list(request):
    filter_name = request.GET.get("filter", "unread")
    if filter_name not in VALID_FILTERS:
        filter_name = "unread"
    tag_name = request.GET.get("tag", "").strip()
    collection_name = request.GET.get("collection", "").strip()
    query = request.GET.get("q", "").strip()

    qs = Bookmark.objects.all()

    if filter_name == "unread":
        qs = qs.filter(is_read=False, is_archived=False)
    elif filter_name == "read":
        qs = qs.filter(is_read=True, is_archived=False)
    elif filter_name == "archived":
        qs = qs.filter(is_archived=True)
    elif filter_name == "favorites":
        qs = qs.filter(is_favorite=True, is_archived=False)
    # "all" -> no state filter

    if tag_name:
        qs = qs.filter(tags__name=tag_name)
    if collection_name:
        qs = qs.filter(collection__name=collection_name)
    if query:
        qs = qs.filter(
            Q(title__icontains=query) | Q(description__icontains=query) | Q(url__icontains=query)
        )

    qs = qs.distinct()

    context = {
        "bookmarks": qs,
        "filter_name": filter_name,
        "tag_name": tag_name,
        "collection_name": collection_name,
        "query": query,
        "tags": Tag.objects.all(),
        "collections": Collection.objects.all(),
        "is_empty": not qs.exists(),
    }
    return render(request, "bookmarks/list.html", context)


@login_required
def add_bookmark(request):
    if request.method == "POST":
        form = AddBookmarkForm(request.POST)
        if form.is_valid():
            raw_url = form.cleaned_data["url"]
            normalized = normalize_url(raw_url)
            existing = Bookmark.objects.filter(url_normalized=normalized).first()
            if existing:
                messages.info(request, "Already saved — showing the existing bookmark.")
                return redirect(reverse("bookmark_detail", args=[existing.pk]))

            bookmark = Bookmark(url=raw_url)
            bookmark.save()

            title, description, favicon_url = fetch_metadata(raw_url)
            if title:
                bookmark.title = title
            if description:
                bookmark.description = description
            if favicon_url:
                bookmark.favicon_url = favicon_url
            bookmark.save()

            for tag_name in form.cleaned_data.get("tags", []):
                tag, _ = Tag.objects.get_or_create(name=tag_name)
                bookmark.tags.add(tag)

            collection_name = form.cleaned_data.get("collection_name", "").strip()
            if collection_name:
                collection, _ = Collection.objects.get_or_create(name=collection_name)
                bookmark.collection = collection
                bookmark.save()

            messages.success(request, "Bookmark saved.")
            return redirect(reverse("bookmark_list"))
    else:
        form = AddBookmarkForm()

    return render(request, "bookmarks/add.html", {"form": form})


@login_required
def bookmark_detail(request, pk):
    bookmark = get_object_or_404(Bookmark, pk=pk)
    return render(request, "bookmarks/detail.html", {"bookmark": bookmark})


@login_required
@require_POST
def toggle_read(request, pk):
    bookmark = get_object_or_404(Bookmark, pk=pk)
    bookmark.is_read = not bookmark.is_read
    bookmark.save()
    return redirect(request.META.get("HTTP_REFERER") or reverse("bookmark_list"))


@login_required
@require_POST
def toggle_archive(request, pk):
    bookmark = get_object_or_404(Bookmark, pk=pk)
    bookmark.is_archived = not bookmark.is_archived
    bookmark.save()
    return redirect(request.META.get("HTTP_REFERER") or reverse("bookmark_list"))


@login_required
@require_POST
def toggle_favorite(request, pk):
    bookmark = get_object_or_404(Bookmark, pk=pk)
    bookmark.is_favorite = not bookmark.is_favorite
    bookmark.save()
    return redirect(request.META.get("HTTP_REFERER") or reverse("bookmark_list"))


@login_required
def delete_bookmark(request, pk):
    bookmark = get_object_or_404(Bookmark, pk=pk)
    if request.method == "POST":
        bookmark.delete()
        messages.success(request, "Bookmark deleted.")
        return redirect(reverse("bookmark_list"))
    return render(request, "bookmarks/delete_confirm.html", {"bookmark": bookmark})
