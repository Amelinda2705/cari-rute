from math import radians, sin, cos, sqrt, atan2

import networkx as nx
import osmnx as ox

from buildings.models import BikunStop

G_DRIVE = ox.load_graphml("data/ui_drive.graphml")
G_WALK = ox.load_graphml("data/ui_walk.graphml")

def route(G, from_node, to_node):
    path = nx.shortest_path(G, from_node, to_node, weight="length")
    distance = nx.path_weight(G, path, weight="length")

    return path, distance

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
            sin(dlat/2) ** 2 + cos(lat1) * sin(dlon/2) ** 2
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