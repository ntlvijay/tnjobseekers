from django.urls import path

from listings import views

app_name = "listings"

urlpatterns = [
    path("", views.index, name="index"),
    path("<slug:slug>/", views.detail, name="detail"),
]
