from django.urls import include, path
from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("api/upcoming/", views.upcoming_alarms, name="upcoming_alarms")
]