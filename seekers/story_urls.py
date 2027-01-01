from django.urls import path

from seekers import story_views

app_name = "stories"

urlpatterns = [
    path("", story_views.story_list, name="list"),
    path("new/", story_views.story_create, name="create"),
    path("comments/<int:pk>/delete/", story_views.story_comment_delete, name="comment-delete"),
    path("comments/<int:pk>/report/", story_views.story_comment_report, name="comment-report"),
    path("<slug:slug>/", story_views.story_detail, name="detail"),
    path("<slug:slug>/edit/", story_views.story_edit, name="edit"),
    path("<slug:slug>/delete/", story_views.story_delete, name="delete"),
    path("<slug:slug>/report/", story_views.story_report, name="report"),
    path("<slug:slug>/react/", story_views.story_react, name="react"),
]
