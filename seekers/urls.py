from django.urls import path

from seekers import views

app_name = "seekers"

urlpatterns = [
    path("", views.request_list, name="list"),
    path("new/", views.request_create, name="create"),
    path("comments/<int:pk>/delete/", views.comment_delete, name="comment-delete"),
    path("<slug:slug>/", views.request_detail, name="detail"),
    path("<slug:slug>/edit/", views.request_edit, name="edit"),
    path("<slug:slug>/delete/", views.request_delete, name="delete"),
]
