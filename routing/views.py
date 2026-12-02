from django.http import JsonResponse
from django.shortcuts import render
from django.views.decorators.http import require_GET
from .services import find_bikun_trip, estimate_bikun_time

from buildings.models import BikunStop

def bikun_stops_api(request):
    stops = BikunStop.objects.all().order_by("line", "order")

    data = [
        {
            "id": stop.id,
            "name": stop.name,
            "line": stop.line,
            "order": stop.order,
            "lat": stop.lat,
            "lng": stop.lng,
        }
        for stop in stops
    ]

    return JsonResponse({"stops": data})

@require_GET
def bikun_trip_api(request):
    start_id = request.GET.get("start_id")
    end_id = request.GET.get("end_id")

    if not start_id or not end_id:
        return JsonResponse(
            {"error": "start_id and end_id are required"},
            status = 400
        )

    try: 
        start = BikunStop.objects.get(id=start_id)
        end = BikunStop.objects.get(id=end_id)
    except BikunStop.DoesNotExist:
        return JsonResponse(
            {"error": "Stop not found"},
            status=404
        )

    trip = find_bikun_trip(start, end)

    if trip is None:
        return JsonResponse(
            {"error": "No direct Bikun route available"},
            status=404
        )

    estimate = estimate_bikun_time(trip)

    data = {
        "start": start.name,
        "destination": end.name,
        "line": start.line,
        "stops": [
            {
                "id": stop.id,
                "name": stop.name,
                "order": stop.order,
            }
            for stop in trip
        ],
        "estimate": estimate,
    }

    return JsonResponse(data)
        
