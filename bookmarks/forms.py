from django import forms

from .models import Bookmark, Collection


class AddBookmarkForm(forms.Form):
    url = forms.URLField(
        max_length=2048,
        widget=forms.URLInput(attrs={"placeholder": "https://example.com/article", "autofocus": True}),
    )
    tags = forms.CharField(
        max_length=512,
        required=False,
        help_text="Comma-separated, e.g. work, python",
        widget=forms.TextInput(attrs={"placeholder": "tag1, tag2"}),
    )
    collection_name = forms.CharField(
        max_length=128,
        required=False,
        widget=forms.TextInput(attrs={"placeholder": "Reading (optional)"}),
    )

    def clean_tags(self):
        raw = self.cleaned_data.get("tags", "")
        names = [t.strip() for t in raw.split(",") if t.strip()]
        # de-dup, case-insensitive on name but keep first-seen casing
        seen = {}
        for n in names:
            seen.setdefault(n.lower(), n)
        return list(seen.values())


class EditBookmarkForm(AddBookmarkForm):
    """Same fields as add, used for the edit view (tags/collection only — URL is immutable after create)."""

    url = forms.URLField(disabled=True, required=False)
