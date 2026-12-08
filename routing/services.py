from math import radians, sin, cos, sqrt, atan2

import networkx as nx
import osmnx as ox

from buildings.models import BikunStop, Building

G_DRIVE = ox.load_graphml("data/ui_drive.graphml")
G_WALK = ox.load_graphml("data/ui_walk.graphml")

# Saat berjalan kaki, orang tidak selalu harus masuk lewat satu node yang
# sama. Gedung yang berbagi node membuat jarak antar-gedung menjadi 0 m,
# sedangkan gedung yang node-nya di sisi berbeda bisa memutar sangat jauh.
# Karena itu setiap gedung mendapat node virtual yang tersambung ke beberapa
# trotoar terdekat, dan gedung-gedung yang benar-benar berdekatan disambung
# langsung.
WALK_BUILDING_RADIUS_M = 120
WALK_BUILDING_PAIR_RADIUS_M = 100
WALK_BUILDING_PAIR_DIFFERENT_FACULTY_RADIUS_M = 80
BUILDING_NODE_PREFIX = "building:"
_WALK_ROUTE_GRAPH = None

# Jalan yang boleh dilalui Bikun. Graph "drive" dari OSMnx membuang
# highway=service, padahal jalan lingkar dalam kampus UI justru bertipe
# service. Karena itu jaringan Bikun diambil dari graph walk lalu difilter
# ke jalan yang bisa dilalui kendaraan.
MOTORABLE_HIGHWAYS = {
    "motorway", "motorway_link",
    "trunk", "trunk_link",
    "primary", "primary_link",
    "secondary", "secondary_link",
    "tertiary", "tertiary_link",
    "unclassified", "residential", "living_street",
    "service", "road",
}

# Graph "drive" bawaan OSMnx tidak memuat service road, sehingga bangunan
# seperti Rektorat bisa ter-snap ke jalan utama yang jauh. Service road yang
# hilang diambil dari graph walk supaya mobil bisa sampai dekat gedung.
CAR_ROAD_HIGHWAYS = {"service", "unclassified"}
NON_CAR_HIGHWAYS = {
    "footway", "path", "steps", "pedestrian", "corridor", "cycleway", "track",
}


def _highway_tags(data):
    highway = data.get("highway")

    if isinstance(highway, (list, tuple, set)):
        return set(highway)

    return {highway} if highway else set()


def _is_motorable(data):
    return bool(_highway_tags(data) & MOTORABLE_HIGHWAYS)


def _add_missing_car_roads(drive_graph, walk_graph):
    for u, v, key, data in walk_graph.edges(keys=True, data=True):
        tags = _highway_tags(data)

        if not (tags & CAR_ROAD_HIGHWAYS):
            continue

        if tags & NON_CAR_HIGHWAYS:
            continue

        if drive_graph.has_edge(u, v):
            continue

        for node in (u, v):
            if node not in drive_graph:
                drive_graph.add_node(node, **walk_graph.nodes[node])

        drive_graph.add_edge(u, v, key=key, **data)

    return drive_graph


G_DRIVE = _add_missing_car_roads(G_DRIVE, G_WALK)


def _build_bikun_graph(walk_graph):
    graph = walk_graph.to_undirected()

    edges = [
        (u, v, key)
        for u, v, key, data in graph.edges(keys=True, data=True)
        if _is_motorable(data)
    ]

    bikun_graph = graph.edge_subgraph(edges).copy()
    bikun_graph.remove_nodes_from(list(nx.isolates(bikun_graph)))

    return bikun_graph


G_BIKUN = _build_bikun_graph(G_WALK)


def _node_highways(graph, node):
    highways = set()

    for _, _, data in graph.edges(node, data=True):
        highways.update(_highway_tags(data))

    return highways


def _is_service_only_node(graph, node):
    highways = _node_highways(graph, node)
    return "service" in highways and not (highways - {"service"})


# Node yang setidaknya punya satu jalan utama (bukan hanya service road).
# Dipakai supaya garis Bikun tidak memotong lewat jalan parkir jika halte
# sebenarnya ada di jalan utama.
BIKUN_MAIN_NODES = [
    node
    for node in G_BIKUN.nodes
    if _node_highways(G_BIKUN, node) - {"service"}
]
G_BIKUN_MAIN = G_BIKUN.subgraph(BIKUN_MAIN_NODES).copy()


def building_walk_node(building):
    """Node virtual untuk gedung pada graph jalan kaki."""
    return f"{BUILDING_NODE_PREFIX}{building.code}"


def _coord_distance(lat1, lng1, lat2, lng2):
    return ox.distance.great_circle(lat1, lng1, lat2, lng2)


def _walk_node_candidates(building):
    """Node trotoar di sekitar gedung, diurutkan dari yang terdekat."""
    candidates = []

    for node, data in G_WALK.nodes(data=True):
        distance = _coord_distance(
            building.lat,
            building.lng,
            data["y"],
            data["x"],
        )

        if distance <= WALK_BUILDING_RADIUS_M:
            candidates.append((distance, node))

    if candidates:
        return sorted(candidates)

    # Jaring pengaman: kalau tidak ada node dalam radius, tetap sambungkan
    # gedung ke node terdekat supaya rute tidak hilang.
    node = ox.distance.nearest_nodes(G_WALK, X=building.lng, Y=building.lat)
    data = G_WALK.nodes[node]
    return [
        (
            _coord_distance(building.lat, building.lng, data["y"], data["x"]),
            node,
        )
    ]


def _add_walk_edge(graph, u, v, distance, edge_type):
    attrs = {
        "length": float(distance),
        "highway": "footway",
        edge_type: True,
    }
    graph.add_edge(u, v, key=edge_type, **attrs)
    graph.add_edge(v, u, key=edge_type, **attrs)


def get_walk_route_graph():
    """Graph jalan kaki dengan node virtual di setiap gedung.

    Graph dibuat sekali lalu dipakai ulang. Ini memperbaiki dua masalah:
    gedung yang berbagi node tidak lagi menghasilkan jarak 0 m, dan gedung
    yang berdekatan bisa memakai pintu/trotoar di sisi yang paling dekat.
    """
    global _WALK_ROUTE_GRAPH

    if _WALK_ROUTE_GRAPH is not None:
        return _WALK_ROUTE_GRAPH

    graph = G_WALK.copy()
    buildings = list(Building.objects.all())

    for building in buildings:
        graph.add_node(
            building_walk_node(building),
            y=building.lat,
            x=building.lng,
            building=True,
        )

    for building in buildings:
        virtual_node = building_walk_node(building)

        for distance, node in _walk_node_candidates(building):
            _add_walk_edge(
                graph,
                virtual_node,
                node,
                distance,
                "building_connector",
            )

    for index, first in enumerate(buildings):
        for second in buildings[index + 1:]:
            distance = _coord_distance(
                first.lat,
                first.lng,
                second.lat,
                second.lng,
            )
            same_faculty = first.faculty == second.faculty
            max_distance = (
                WALK_BUILDING_PAIR_RADIUS_M
                if same_faculty
                else WALK_BUILDING_PAIR_DIFFERENT_FACULTY_RADIUS_M
            )

            if distance <= max_distance:
                _add_walk_edge(
                    graph,
                    building_walk_node(first),
                    building_walk_node(second),
                    distance,
                    "building_pair",
                )

    _WALK_ROUTE_GRAPH = graph
    return graph


def route(G, from_node, to_node):
    if from_node not in G:
         raise ValueError(f"Starting node {from_node} not found in graph")

    if to_node not in G:
         raise ValueError(f"Destination node {to_node} not found in graph")
         
    path = nx.shortest_path(G, from_node, to_node, weight="length")
    distance = nx.path_weight(G, path, weight="length")

    return path, distance


def path_to_latlngs(G, path):
    """Convert graph path into coordinates following real road geometry."""
    if len(path) == 1:
        node = G.nodes[path[0]]
        return [[node["y"], node["x"]]]

    coords = []

    for u, v in zip(path, path[1:]):
        edge_data = G.get_edge_data(u, v)

        # Pilih edge dengan length terkecil jika ada parallel edges.
        edge = min(
            edge_data.values(),
            key=lambda data: data.get("length", float("inf"))
        )

        u_point = [G.nodes[u]["y"], G.nodes[u]["x"]]
        v_point = [G.nodes[v]["y"], G.nodes[v]["x"]]

        geometry = edge.get("geometry")

        if geometry is not None:
            points = [[lat, lng] for lng, lat in geometry.coords]

            # Pastikan urutan koordinat mengikuti arah u -> v.
            distance_first = (
                (points[0][0] - u_point[0]) ** 2
                + (points[0][1] - u_point[1]) ** 2
            )
            distance_last = (
                (points[-1][0] - u_point[0]) ** 2
                + (points[-1][1] - u_point[1]) ** 2
            )

            if distance_last < distance_first:
                points.reverse()
        else:
            points = []

        # Pastikan geometry dimulai dan berakhir di node yang benar.
        points = [u_point] + points + [v_point]

        # Hilangkan koordinat berurutan yang duplikat.
        for point in points:
            if not coords or point != coords[-1]:
                coords.append(point)

    return coords


def _node_distance(stop, graph, node):
    data = graph.nodes[node]
    return ox.distance.great_circle(
        stop.lat,
        stop.lng,
        data["y"],
        data["x"],
    )


def _nearest_main_node(stop):
    node = ox.distance.nearest_nodes(
        G_BIKUN_MAIN,
        X=stop.lng,
        Y=stop.lat,
    )
    return node, _node_distance(stop, G_BIKUN_MAIN, node)


def _bikun_stop_node(stop):
    """Node graph Bikun untuk sebuah halte.

    Node tersimpan dipakai kalau masih ada di graph. Kalau node itu hanya
    tersambung ke service road (jalan parkir), cari node terdekat di jalan
    utama selama jaraknya tidak jauh berbeda.
    """
    if stop.node_id in G_BIKUN:
        stored_node = stop.node_id
        stored_distance = _node_distance(stop, G_BIKUN, stored_node)

        if not _is_service_only_node(G_BIKUN, stored_node):
            return stored_node

        main_node, main_distance = _nearest_main_node(stop)

        if main_distance <= stored_distance + 15:
            return main_node

        return stored_node

    nearest_node = ox.distance.nearest_nodes(
        G_BIKUN,
        X=stop.lng,
        Y=stop.lat,
    )
    nearest_distance = _node_distance(stop, G_BIKUN, nearest_node)
    main_node, main_distance = _nearest_main_node(stop)

    if main_distance <= nearest_distance + 15:
        return main_node

    return nearest_node


def _with_endpoints(geometry, start_point, end_point):
    coords = [start_point] + geometry + [end_point]
    cleaned = []

    for point in coords:
        if not cleaned or point != cleaned[-1]:
            cleaned.append(point)

    return cleaned


def get_bikun_geometry(trip):
    stops = list(trip)

    if not stops:
        return []

    if len(stops) == 1:
        return [[stops[0].lat, stops[0].lng]]

    coords = []

    for start, end in zip(stops, stops[1:]):
        start_node = _bikun_stop_node(start)
        end_node = _bikun_stop_node(end)

        path, _ = route(
            G_BIKUN,
            start_node,
            end_node
        )

        segment = path_to_latlngs(G_BIKUN, path)

        # Sambungkan garis ke titik halte asal/tujuan segmen.
        segment = _with_endpoints(
            segment,
            [start.lat, start.lng],
            [end.lat, end.lng],
        )

        if not coords:
            coords.extend(segment)
        else:
            coords.extend(segment[1:])

    return coords


def calculate_multimodal_geometry(candidate):
    start_building = candidate.get("start_building")
    end_building = candidate.get("end_building")
    start_stop = candidate["start_stop"]
    end_stop = candidate["end_stop"]

    walk_graph = get_walk_route_graph()

    start_walk = path_to_latlngs(
        walk_graph, candidate["start_walk_path"]
    )
    end_walk = path_to_latlngs(
        walk_graph, list(reversed(candidate["end_walk_path"]))
    )

    if start_building is not None:
        start_walk = _with_endpoints(
            start_walk,
            [start_building.lat, start_building.lng],
            [start_stop.lat, start_stop.lng],
        )

    if end_building is not None:
        end_walk = _with_endpoints(
            end_walk,
            [end_stop.lat, end_stop.lng],
            [end_building.lat, end_building.lng],
        )

    return {
        "start_walk_geometry": start_walk,
        "bikun_geometry": get_bikun_geometry(
            candidate["trip"]
        ),
        "end_walk_geometry": end_walk,
    }

def estimate_route_time(distance_m, mode):
     speeds = {
          "walking": 4,
          "motor": 25,
          "car": 20,
     }

     speed = speeds[mode]

     time_minutes = (distance_m / 1000) / speed * 60

     return round(time_minutes, 2)

def get_bikun_route(line):
    return list(
        BikunStop.objects.filter(line=line).order_by("order")
    )


def find_bikun_trip(start_stop, end_stop):
    """Rute Bikun satu arah mengikuti urutan halte.

    Bikun UI berjalan satu arah dan berputar kembali ke awal jalur. Kalau
    halte tujuan sudah terlewati, penumpang tetap di bus sampai jalur
    berputar (wrap-around), bukan dianggap tidak ada rute.
    """
    if start_stop.id == end_stop.id:
        return None

    if start_stop.line != end_stop.line:
        return None

    stops = get_bikun_route(start_stop.line)
    start_index = next(
        (i for i, stop in enumerate(stops) if stop.id == start_stop.id),
        None,
    )
    end_index = next(
        (i for i, stop in enumerate(stops) if stop.id == end_stop.id),
        None,
    )

    if start_index is None or end_index is None:
        return None

    if start_index < end_index:
        return stops[start_index:end_index + 1]

    return stops[start_index:] + stops[:end_index + 1]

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

_BIKUN_SEGMENT_DISTANCE_CACHE = {}


def _bikun_segment_distance(start, end):
    key = (start.line, start.order, end.order)

    if key not in _BIKUN_SEGMENT_DISTANCE_CACHE:
        _, distance = route(
            G_BIKUN,
            _bikun_stop_node(start),
            _bikun_stop_node(end),
        )
        _BIKUN_SEGMENT_DISTANCE_CACHE[key] = distance

    return _BIKUN_SEGMENT_DISTANCE_CACHE[key]


def estimate_bikun_time(trip, speed_kmh=20, waiting_minutes=5):
    distance = 0
    stops = list(trip)

    for i in range(len(stops) - 1):
        distance += _bikun_segment_distance(stops[i], stops[i + 1])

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


_NEAREST_BIKUN_STOPS_CACHE = {}


def get_nearest_bikun_stops_by_route(building, limit=None):
    """Jarak jalan kaki dari gedung ke setiap halte Bikun.

    Semua halte dihitung karena jalur Bikun satu arah: halte yang paling
    dekat belum tentu menghasilkan perjalanan terbaik. Hasil di-cache supaya
    perhitungan kandidat tetap cepat.
    """
    cache_key = (building.code, limit)

    if cache_key in _NEAREST_BIKUN_STOPS_CACHE:
        return list(_NEAREST_BIKUN_STOPS_CACHE[cache_key])

    graph = get_walk_route_graph()
    start_node = building_walk_node(building)
    results = []

    for stop in BikunStop.objects.all():
        try:
            path, distance = route(graph, start_node, stop.node_id)
        except (ValueError, nx.NetworkXNoPath):
            continue

        results.append({
            "stop": stop,
            "path": path,
            "distance": distance,
        })

    results.sort(key=lambda item: item["distance"])

    if limit is not None:
        results = results[:limit]

    _NEAREST_BIKUN_STOPS_CACHE[cache_key] = results
    return list(results)

def find_bikun_candidates(start_building, end_building):
    start_stops = get_nearest_bikun_stops_by_route(start_building)
    end_stops = get_nearest_bikun_stops_by_route(end_building)

    candidates = []

    for start in start_stops:
        for end in end_stops:
            trip = find_bikun_trip(
                start["stop"],
                end["stop"]
            )

            if trip is not None:
                candidates.append({
                    "start_building": start_building,
                    "end_building": end_building,
                    "start_stop": start["stop"],
                    "end_stop": end["stop"],
                    "start_walk_path": start["path"],
                    "end_walk_path": end["path"],
                    "start_walk_distance": start["distance"],
                    "end_walk_distance": end["distance"],
                    "walk_distance": (
                        start["distance"] + end["distance"]
                    ),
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
        "start_walk_distance_m": round(
            candidate["start_walk_distance"], 2
        ),
        "bikun_minutes": bikun_time["total_minutes"],
        "bikun_travel_minutes": bikun_time["travel_minutes"],
        "bikun_waiting_minutes": bikun_time["waiting_minutes"],
        "end_walk_minutes": end_walk_time,
        "end_walk_distance_m": round(
            candidate["end_walk_distance"], 2
        ),
        "total_minutes": round(total_time, 2),
        "bikun_distance_m": bikun_time["distance_m"],
        "walk_distance_m": round(candidate["walk_distance"], 2),
    }

def find_best_multimodal_route(start_building, end_building):
    candidates = find_bikun_candidates(
        start_building,
        end_building
    )

    if not candidates:
        return None

    # Prioritas pertama: halte turun harus paling dekat dengan gedung tujuan.
    # Kalau yang diminimalkan total jalan kaki, bisa muncul rute yang turun
    # di halte lain (misalnya Balai Sidang) lalu jalan jauh ke FKM.
    min_end_walk_distance = min(
        candidate["end_walk_distance"]
        for candidate in candidates
    )

    # Alternatif dengan selisih maksimal 50 meter masih dianggap hampir
    # sama. Jangan terlalu longgar, karena bisa membuat penumpang turun di
    # halte berikutnya lalu berjalan jauh ke gedung tujuan.
    shortlisted = [
        candidate
        for candidate in candidates
        if candidate["end_walk_distance"] <= min_end_walk_distance + 50
    ]

    best_candidate = None
    best_estimate = None

    # Prioritas kedua: total waktu paling singkat
    for candidate in shortlisted:
        estimate = calculate_multimodal_time(candidate)

        if (
            best_estimate is None
            or estimate["total_minutes"] < best_estimate["total_minutes"]
        ):
            best_candidate = candidate
            best_estimate = estimate

    if best_candidate is None:
        return None

    # Jangan tampilkan Bikun untuk perjalanan yang jelas lebih cepat jalan
    # kaki. Ini juga mencegah rute aneh seperti naik-turun di halte yang sama
    # hanya untuk memutar satu putaran penuh.
    walking_distance = None
    walking_minutes = None

    try:
        _, walking_distance = route(
            get_walk_route_graph(),
            building_walk_node(start_building),
            building_walk_node(end_building),
        )
        walking_minutes = estimate_route_time(walking_distance, "walking")
    except (ValueError, nx.NetworkXNoPath):
        pass

    if walking_distance is not None:
        # Untuk jarak yang benar-benar dekat, Bikun tidak masuk akal.
        if walking_distance <= 400:
            return None

        # Kalau Bikun memutar jauh dan jauh lebih lambat daripada jalan kaki,
        # jangan tampilkan rute yang menyesatkan.
        if best_estimate["total_minutes"] > (walking_minutes * 2) + 5:
            return None

    return {
        "candidate": best_candidate,
        "estimate": best_estimate,
        "walking_distance_m": walking_distance,
        "walking_minutes": walking_minutes,
    }