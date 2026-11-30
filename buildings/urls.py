from django.urls import path
from . import views

urlpatterns = [
    path(
        "api/buildings",
        views.buildings_api,
        name="buildings_api"
    )
]