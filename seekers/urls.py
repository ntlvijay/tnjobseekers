from django.urls import path

from seekers import views

app_name = "seekers"

urlpatterns = [
    path("", views.request_list, name="list"),
    path("new/", views.request_create, name="create"),
    path("comments/<int:pk>/delete/", views.comment_delete, name="comment-delete"),
    path("comments/<int:pk>/react/", views.comment_react, name="comment-react"),
    path("comments/<int:pk>/report/", views.comment_report, name="comment-report"),
    path("<slug:slug>/thread/", views.thread_snapshot, name="thread"),
    path("<slug:slug>/typing/", views.thread_typing, name="typing"),
    path("<slug:slug>/report/", views.request_report, name="report"),
    path("<slug:slug>/", views.request_detail, name="detail"),
    path("<slug:slug>/edit/", views.request_edit, name="edit"),
    path("<slug:slug>/toggle-hired/", views.request_toggle_hired, name="toggle-hired"),
    path("<slug:slug>/delete/", views.request_delete, name="delete"),
]
