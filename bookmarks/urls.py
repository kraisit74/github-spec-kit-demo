from django.urls import path

from . import views

urlpatterns = [
    path("", views.bookmark_list, name="bookmark_list"),
    path("add/", views.add_bookmark, name="add_bookmark"),
    path("bookmark/<int:pk>/", views.bookmark_detail, name="bookmark_detail"),
    path("bookmark/<int:pk>/toggle-read/", views.toggle_read, name="toggle_read"),
    path("bookmark/<int:pk>/toggle-archive/", views.toggle_archive, name="toggle_archive"),
    path("bookmark/<int:pk>/toggle-favorite/", views.toggle_favorite, name="toggle_favorite"),
    path("bookmark/<int:pk>/delete/", views.delete_bookmark, name="delete_bookmark"),
]
