from django.urls import path

from seekers import dm_views

app_name = "dm"

urlpatterns = [
    path("", dm_views.inbox, name="inbox"),
    path("new/request/<slug:slug>/", dm_views.start_request_for_post, name="start-post"),
    path("new/member/<slug:handle>/", dm_views.start_request_for_member, name="start-member"),
    path("<uuid:public_id>/", dm_views.thread_detail, name="thread"),
    path("<uuid:public_id>/accept/", dm_views.thread_accept, name="accept"),
    path("<uuid:public_id>/decline/", dm_views.thread_decline, name="decline"),
    path("<uuid:public_id>/block/", dm_views.thread_block, name="block"),
    path("<uuid:public_id>/report/", dm_views.thread_report, name="report"),
    path("<uuid:public_id>/poll/", dm_views.thread_poll, name="poll"),
]
