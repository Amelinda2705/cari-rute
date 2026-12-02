from django.urls import path

from . import views

urlpatterns = [
    path("bikun-stops/", views.bikun_stops_api, name="bikun_stops_api"),
    path("bikun-trip/", views.bikun_trip_api, name="bikun_trip_api"),
]