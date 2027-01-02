from django.contrib import admin
from django.contrib.auth.views import (
    PasswordChangeDoneView,
    PasswordResetCompleteView,
    PasswordResetDoneView,
)
from django.urls import include, path

from pages import views as page_views
from pages.feeds import JobRequestFeed

from seekers import google_auth
from seekers import profile_views
from seekers import views as seeker_views

admin.site.site_header = "வேலைPechu"
admin.site.site_title = "வேலைPechu"
admin.site.index_title = "Staff"

urlpatterns = [
    path("admin/", admin.site.urls),
    path("accounts/register/", seeker_views.register, name="register"),
    path("accounts/login/", seeker_views.SeekerLoginView.as_view(), name="login"),
    path("accounts/google/", google_auth.google_sign_in, name="google-login"),
    path("accounts/google/csrf/", google_auth.google_csrf, name="google-csrf"),
    path("accounts/logout/", seeker_views.SeekerLogoutView.as_view(), name="logout"),
    path("accounts/profile/", profile_views.my_profile, name="profile"),
    path("members/", include("seekers.profile_urls")),
    path("messages/", include("seekers.dm_urls")),
    path("accounts/password-reset/", seeker_views.SeekerPasswordResetView.as_view(), name="password_reset"),
    path(
        "accounts/password-reset/sent/",
        PasswordResetDoneView.as_view(template_name="accounts/password_reset_done.html"),
        name="password_reset_done",
    ),
    path(
        "accounts/password-reset/<uidb64>/<token>/",
        seeker_views.SeekerPasswordResetConfirmView.as_view(),
        name="password_reset_confirm",
    ),
    path(
        "accounts/password-reset/done/",
        PasswordResetCompleteView.as_view(template_name="accounts/password_reset_complete.html"),
        name="password_reset_complete",
    ),
    path(
        "accounts/password/",
        seeker_views.SeekerPasswordChangeView.as_view(),
        name="password_change",
    ),
    path(
        "accounts/password/done/",
        PasswordChangeDoneView.as_view(template_name="accounts/password_change_done.html"),
        name="password_change_done",
    ),
    path("requests/", include("seekers.urls")),
    path("layoff/stories/", include("seekers.story_urls")),
    path("listings/", include("listings.urls")),
    path("", include("pages.urls")),
    path("", page_views.home, name="home"),
    path("lang/<slug:code>/", page_views.set_lang, name="set-lang"),
    path("ping/", page_views.ping, name="ping"),
    path("health/", page_views.health, name="health"),
    path("sw.js", page_views.service_worker_js, name="service-worker"),
    path("offline/", page_views.offline_page, name="offline"),
    path("favicon.ico", page_views.favicon_ico, name="favicon-ico"),
    path("llms.txt", page_views.llms_txt, name="llms-txt"),
    path("ads.txt", page_views.ads_txt, name="ads-txt"),
    path("robots.txt", page_views.robots_txt, name="robots"),
    path("sitemap.xml", page_views.sitemap_xml, name="sitemap"),
    path("news-sitemap.xml", page_views.news_sitemap_xml, name="news-sitemap"),
    path("google<str:token>.html", page_views.google_site_verify, name="google-site-verify"),
    path("feed/", page_views.feed_page, name="feed-page"),
    path("feed.xml", JobRequestFeed(), name="feed"),
]
