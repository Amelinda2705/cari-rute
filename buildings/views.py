from django.http import JsonResponse
from django.shortcuts import render

from buildings.models import Building

def buildings_api(request):
    data = list(
        Building.objects.values(
            "id",
            "code",
            "name",
            "faculty",
            "lat",
            "lng"
        )
    )

    return JsonResponse(data, safe=False)


