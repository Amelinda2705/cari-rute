from django.http import JsonResponse
from django.views.decorators.http import require_GET
from .services import (
    calculate_multimodal_geometry,
    estimate_route_time,
    find_best_multimodal_route,
    find_bikun_trip,
    estimate_bikun_time,
    get_bikun_geometry,
    G_DRIVE,
    building_walk_node,
    get_walk_route_graph,
    path_to_latlngs,
    route,
    estimate_opang_fare,
)
import networkx as nx
import osmnx as ox
from buildings.models import BikunStop, Building


def _add_building_connectors(geometry, start, end):
    """Sambungkan ujung rute ke titik gedung asal/tujuan."""
    coords = [[start.lat, start.lng]] + geometry + [[end.lat, end.lng]]
    cleaned = []

    for point in coords:
        if not cleaned or point != cleaned[-1]:
            cleaned.append(point)

    return cleaned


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
        "start_stop_id": start.id,
        "end_stop_id": end.id,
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

    # Geometry cukup diminta oleh mode "Halte ke halte". Mode "Jalan + Bikun"
    # sudah mendapat geometry dari endpoint multimodal.
    if request.GET.get("geometry", "1").lower() not in ("0", "false", "no"):
        data["geometry"] = get_bikun_geometry(trip)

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
        G = get_walk_route_graph()
        start_node = building_walk_node(start)
        end_node = building_walk_node(end)
    elif mode in ["motor", "car"]:
        G = G_DRIVE
        # Snap ulang ke graph mobil terbaru (sudah termasuk service road),
        # karena drive_node_id lama bisa menunjuk ke jalan yang jauh.
        start_node = ox.distance.nearest_nodes(G, X=start.lng, Y=start.lat)
        end_node = ox.distance.nearest_nodes(G, X=end.lng, Y=end.lat)
    else:
        return JsonResponse(
            {"error": "Invalid transport mode"},
            status=400
        )

    try:
        path, road_distance = route(G, start_node, end_node)
        road_geometry = path_to_latlngs(G, path)
        geometry = road_geometry

        start_walk_m = 0
        end_walk_m = 0
        start_walk_geometry = []
        end_walk_geometry = []

        if mode in ["motor", "car"]:
            # Mobil tidak masuk ke gedung: ada jalan kaki sebentar ke jalan.
            start_walk_m = ox.distance.great_circle(
                start.lat,
                start.lng,
                G.nodes[start_node]["y"],
                G.nodes[start_node]["x"],
            )
            end_walk_m = ox.distance.great_circle(
                end.lat,
                end.lng,
                G.nodes[end_node]["y"],
                G.nodes[end_node]["x"],
            )
            start_walk_geometry = [
                [start.lat, start.lng],
                [G.nodes[start_node]["y"], G.nodes[start_node]["x"]],
            ]
            end_walk_geometry = [
                [G.nodes[end_node]["y"], G.nodes[end_node]["x"]],
                [end.lat, end.lng],
            ]
            geometry = _add_building_connectors(road_geometry, start, end)

        start_walk_min = estimate_route_time(start_walk_m, "walking")
        end_walk_min = estimate_route_time(end_walk_m, "walking")
        road_min = estimate_route_time(road_distance, mode)

        if mode in ["motor", "car"]:
            distance = road_distance + start_walk_m + end_walk_m
            time_min = round(start_walk_min + road_min + end_walk_min, 2)
        else:
            distance = road_distance
            time_min = road_min

        if mode == "motor":
            cost = estimate_opang_fare()
        else: 
            cost = 0

        walking_distance = None
        walking_min = None

        if mode in ["motor", "car"]:
            try:
                _, walking_distance = route(
                    get_walk_route_graph(),
                    building_walk_node(start),
                    building_walk_node(end),
                )
                walking_min = estimate_route_time(
                    walking_distance,
                    "walking",
                )
            except (ValueError, nx.NetworkXNoPath):
                pass
    except ValueError:
        return JsonResponse(
            {"error": "Building node not available"},
            status=400
        )

    recommend_walking = bool(
        mode in ["motor", "car"]
        and walking_min is not None
        and walking_distance is not None
        and walking_distance <= 2000
        and walking_min + 1 < time_min
    )

    data = {
        "start": start.name,
        "destination": end.name,
        "mode": mode,
        "dist_m": round(distance, 2),
        "geometry": geometry,
        "time_min": time_min,
        "cost": cost,
        "total_nodes": len(path),
        "start_walk_geometry": start_walk_geometry,
        "start_walk_m": round(start_walk_m, 2),
        "start_walk_min": start_walk_min,
        "road_geometry": road_geometry,
        "road_m": round(road_distance, 2),
        "road_min": road_min,
        "end_walk_geometry": end_walk_geometry,
        "end_walk_m": round(end_walk_m, 2),
        "end_walk_min": end_walk_min,
        "walking_distance_m": (
            round(walking_distance, 2)
            if walking_distance is not None
            else None
        ),
        "walking_min": walking_min,
        "recommend_walking": recommend_walking,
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
                {"error": "No efficient Bikun route available"},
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
            "start_stop_id": candidate["start_stop"].id,
            "end_stop_id": candidate["end_stop"].id,
            "estimate": result["estimate"],
            "walking_distance_m": result.get("walking_distance_m"),
            "walking_minutes": result.get("walking_minutes"),
            **geometry,
        }


        return JsonResponse(data)
    except nx.NetworkXNoPath:
        return JsonResponse(
            {"error": "No walking or Bikun path available"},
            status=404
        )
