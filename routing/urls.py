from django.urls import path

from . import views

urlpatterns = [
    path("bikun-stops/", views.bikun_stops_api, name="bikun_stops_api"),
    path("bikun-trip/", views.bikun_trip_api, name="bikun_trip_api"),
    path("building-route/", views.building_route_api, name="building_route_api"),
    path("multimodal-route/", views.multimodal_route_api, name="multimodal_route_api"),
]