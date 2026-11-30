import networkx as nx
import osmnx as ox

G_DRIVE = ox.load_graphml("data/ui_drive.graphml")
G_WALK = ox.load_graphml("data/ui_walk.graphml")

def route(G, from_node, to_node):
    path = nx.shortest_path(G, from_node, to_node, weight="length")
    distance = nx.path_weight(G, path, weight="length")

    return path, distance
