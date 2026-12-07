from django.urls import path
from . import views

urlpatterns = [
    path(
        "api/buildings",
        views.buildings_api,
        name="buildings_api"
    ),
    path(
        "api/health",
        views.health_api,
        name="health_api"
    )
]