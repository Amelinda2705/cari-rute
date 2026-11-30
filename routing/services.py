import networkx as nx
import osmnx as ox

G_WALK = nx.read_graphml("data/ui_walk.graphml")

def route(G, from_node, to_node):
    path = nx.shortest_path(G, from_node, to_node, weight="length",),
    dist = nx.path_weight(G, path, from_node, to_node, weight="length"),

    return path, dist