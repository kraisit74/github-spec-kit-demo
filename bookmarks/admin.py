from django.contrib import admin

from .models import Bookmark, Collection, Tag

admin.site.register(Tag)
admin.site.register(Collection)
admin.site.register(Bookmark)
