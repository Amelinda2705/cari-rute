from math import radians, sin, cos, sqrt, atan2

import networkx as nx
import osmnx as ox

from buildings.models import BikunStop

G_DRIVE = ox.load_graphml("data/ui_drive.graphml")
G_WALK = ox.load_graphml("data/ui_walk.graphml")

def route(G, from_node, to_node):
    if from_node not in G:
         raise ValueError(f"Starting node {from_node} not found in graph")

    if to_node not in G:
         raise ValueError(f"Destination node {to_node} not found in graph")
         
    path = nx.shortest_path(G, from_node, to_node, weight="length")
    distance = nx.path_weight(G, path, weight="length")

    return path, distance

def estimate_route_time(distance_m, mode):
     speeds = {
          "walking": 4,
          "motor": 25,
          "car": 20,
     }

     speed = speeds[mode]

     time_minutes = (distance_m / 1000) / speed * 60

     return round(time_minutes, 2)

def get_nearest_bikun_stops(lat, lng, limit=3):
    stops = BikunStop.objects.all()

    def calculate_distance(stop):
        lat1 = radians(lat)
        lon1 = radians(lng)
        lat2 = radians(stop.lat)
        lon2 = radians(stop.lng)

        dlat = lat2 - lat1
        dlon = lon2 - lon1

        a = (
            sin(dlat/2) ** 2 + cos(lat1) * cos(lat2) * sin(dlon/2) ** 2
        )

        c = 2 * atan2(sqrt(a), sqrt(1 - a))

        return 6371000 * c

    nearest = sorted(
        stops,
        key=calculate_distance
    )

    return nearest[:limit]

def get_bikun_route(line):
    return BikunStop.objects.filter(
        line=line
    ).order_by("order")

def find_bikun_trip(start_stop, end_stop):
    if start_stop.line != end_stop.line:
        return None

    if start_stop.order >= end_stop.order:
        return None

    return get_bikun_route(
        start_stop.line
    ).filter(
        order__gte=start_stop.order,
        order__lte=end_stop.order
    )

def calculate_distance(stop1, stop2):
        lat1 = radians(stop1.lat)
        lon1 = radians(stop1.lng)
        lat2 = radians(stop2.lat)
        lon2 = radians(stop2.lng)

        dlat = lat2 - lat1
        dlon = lon2 - lon1

        a = (
            sin(dlat/2) ** 2 + cos(lat1) * sin(dlon/2) ** 2
        )

        c = 2 * atan2(sqrt(a), sqrt(1 - a))

        return 6371000 * c

def estimate_bikun_time(trip, speed_kmh=20, waiting_minutes=5):
    distance = 0
    stops = list(trip)

    for i in range(len(stops) - 1):
         start = stops[i]
         end = stops[i + 1]

         start_node = ox.distance.nearest_nodes(
              G_DRIVE,
              X=start.lng,
              Y=start.lat
         )

         end_node = ox.distance.nearest_nodes(
              G_DRIVE,
              X=end.lng,
              Y=end.lat
         )

         _, segment_distance = route(
              G_DRIVE,
              start_node,
              end_node
         )

         distance += segment_distance

    travel_minutes = (
         distance / 1000
    ) / speed_kmh * 60

    return {
        "distance_m": round(distance, 2),
        "travel_minutes": round(travel_minutes, 2),
        "waiting_minutes": waiting_minutes,
        "total_minutes": round(travel_minutes + waiting_minutes, 2), 
    }

def estimate_opang_fare():
     return 10000

def get_nearest_bikun_stops_by_route(building, limit=3):
     results = []

     for stop in BikunStop.objects.all():
          try:
               path, distance = route(G_WALK, building.walk_node_id, stop.node_id)

               results.append({
                    "stop": stop,
                    "path": path,
                    "distance": distance
               })
          except(ValueError, nx.NetworkXNoPath):
                continue

     results.sort(key=lambda item: item["distance"])

     return results[:limit]

def find_bikun_candidates(start_building, end_building, limit=3):
    start_stops = get_nearest_bikun_stops_by_route(
        start_building, limit
    )

    end_stops = get_nearest_bikun_stops_by_route(
        end_building, limit
    )

    candidates = []

    for start in start_stops:
        for end in end_stops:
            trip = find_bikun_trip(
                start["stop"],
                end["stop"]
            )

            if trip is not None:
                candidates.append({
                    "start_stop": start["stop"],
                    "end_stop": end["stop"],
                    "start_walk_distance": start["distance"],
                    "end_walk_distance": end["distance"],
                    "trip": trip,
                })

    return candidates


def calculate_multimodal_time(candidate):
    start_stop = candidate["start_stop"]
    end_stop = candidate["end_stop"]

    # 1. Walking: gedung asal -> halte naik
    start_walk_time = estimate_route_time(
        candidate["start_walk_distance"],
        "walking"
    )

    # 2. Bikun: halte naik -> halte turun
    trip = candidate["trip"]
    bikun_time = estimate_bikun_time(trip)

    # 3. Walking: halte turun -> gedung tujuan
    end_walk_time = candidate["end_walk_distance"]

    end_walk_time = estimate_route_time(
        end_walk_time,
        "walking"
    )

    total_time = (
        start_walk_time
        + bikun_time["total_minutes"]
        + end_walk_time
    )

    return {
        "start_walk_minutes": start_walk_time,
        "bikun_minutes": bikun_time["total_minutes"],
        "end_walk_minutes": end_walk_time,
        "total_minutes": round(total_time, 2),
        "bikun_distance_m": bikun_time["distance_m"],
    }

def find_best_multimodal_route(start_building, end_building):
     candidates = find_bikun_candidates(
          start_building, end_building
     )

     if not candidates:
          return None

     best_candidate = None
     best_estimate = None

     for candidate in candidates:
          estimate = calculate_multimodal_time(candidate)

          if (
               best_estimate is None or estimate["total_minutes"] < best_estimate["total_minutes"]
          ):
               best_candidate = candidate
               best_estimate = estimate

     return {
          "candidate": best_candidate,
          "estimate": best_estimate
     }