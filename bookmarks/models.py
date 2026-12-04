from urllib.parse import urlsplit, urlunsplit

from django.db import models


def normalize_url(raw_url: str) -> str:
    """Normalize a URL for dedup purposes: scheme+host+path only,
    lower-cased host, no trailing slash, no query/fragment.
    """
    parts = urlsplit(raw_url.strip())
    scheme = parts.scheme.lower() or "https"
    netloc = parts.netloc.lower()
    path = parts.path.rstrip("/")
    return urlunsplit((scheme, netloc, path, "", ""))


class Tag(models.Model):
    name = models.CharField(max_length=64, unique=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


class Collection(models.Model):
    name = models.CharField(max_length=128, unique=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


class Bookmark(models.Model):
    url = models.URLField(max_length=2048)
    url_normalized = models.CharField(max_length=2048, unique=True, db_index=True, editable=False)
    title = models.CharField(max_length=512, blank=True)
    description = models.TextField(blank=True)
    favicon_url = models.URLField(max_length=2048, blank=True)

    is_read = models.BooleanField(default=False)
    is_archived = models.BooleanField(default=False)
    is_favorite = models.BooleanField(default=False)

    tags = models.ManyToManyField(Tag, blank=True, related_name="bookmarks")
    collection = models.ForeignKey(
        Collection, null=True, blank=True, on_delete=models.SET_NULL, related_name="bookmarks"
    )

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def save(self, *args, **kwargs):
        self.url_normalized = normalize_url(self.url)
        super().save(*args, **kwargs)

    @property
    def display_title(self) -> str:
        return self.title or self.url

    def __str__(self):
        return self.display_title
