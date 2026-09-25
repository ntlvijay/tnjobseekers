from django.urls import path

from pages import views

app_name = "pages"

urlpatterns = [
    path("tools/ctc/", views.ctc, name="ctc"),
    path("tools/resume/", views.resume, name="resume"),
    path("about/", views.about, name="about"),
    path("disclaimer/", views.disclaimer, name="disclaimer"),
    path("privacy/", views.privacy, name="privacy"),
]
