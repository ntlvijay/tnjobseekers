from django.urls import path

from seekers import profile_views

app_name = "profiles"

urlpatterns = [
    path("<slug:handle>/", profile_views.public_profile, name="detail"),
]
