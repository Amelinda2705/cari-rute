from django.http import JsonResponse
from django.views.decorators.http import require_GET
from .services import calculate_multimodal_geometry, estimate_route_time, find_best_multimodal_route, find_bikun_trip, estimate_bikun_time, G_WALK, G_DRIVE, path_to_latlngs, route, estimate_opang_fare
import networkx as nx
from buildings.models import BikunStop, Building

@require_GET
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
        
@require_GET
def building_route_api(request):
    from_code = request.GET.get("from")
    to_code = request.GET.get("to")
    mode = request.GET.get("mode", "walking")


    if not from_code or not to_code:
        return JsonResponse(
            {"error": "from and to are required"},
            status = 400
        )

    try: 
        start = Building.objects.get(code=from_code)
        end = Building.objects.get(code=to_code)
    except Building.DoesNotExist:
        return JsonResponse(
            {"error": "Building not found"},
            status=404
        )

    if mode == "walking":
        G = G_WALK
        start_node = start.walk_node_id
        end_node = end.walk_node_id
    elif mode in ["motor", "car"]:
        G = G_DRIVE
        start_node = start.drive_node_id
        end_node = end.drive_node_id
    else:
        return JsonResponse(
            {"error": "Invalid transport mode"},
            status=400
        )

    try:
        path, distance = route(G, start_node, end_node)
        time_min = estimate_route_time(distance, mode)

        if mode == "motor":
            cost = estimate_opang_fare()
        else: 
            cost = 0
    except ValueError:
        return JsonResponse(
            {"error": "Building node not available"},
            status=400
        )

    data = {
        "start": start.name,
        "destination": end.name,
        "mode": mode,
        "dist_m": round(distance, 2),
        "geometry": path_to_latlngs(G, path),
        "time_min": time_min,
        "cost": cost,
        "total_nodes": len(path),
    }

    return JsonResponse(data)

@require_GET
def multimodal_route_api(request):
    from_code = request.GET.get("from")
    to_code = request.GET.get("to")

    if not from_code or not to_code:
        return JsonResponse(
            {"error": "from and to are required"},
            status=400
        )

    try: 
        start = Building.objects.get(code=from_code)
        end = Building.objects.get(code=to_code)
    except Building.DoesNotExist:
        return JsonResponse(
            {"error": "Building not found"},
            status=404
        )

    try:
        result = find_best_multimodal_route(start, end)

        if result is None:
            return JsonResponse(
                {"error": "No Bikun route available"},
                status=404
            )

        candidate = result["candidate"]
        geometry = calculate_multimodal_geometry(candidate)

        data = {
            "start": start.name,
            "destination": end.name,
            "mode": "bikun",
            "line": candidate["start_stop"].line,
            "start_stop": candidate["start_stop"].name,
            "end_stop": candidate["end_stop"].name,
            "estimate": result["estimate"],
            **geometry,
        }


        return JsonResponse(data)
    except nx.NetworkXNoPath:
        return JsonResponse(
            {"error": "No walking or Bikun path available"},
            status=404
        )
