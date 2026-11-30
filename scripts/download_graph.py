import osmnx as ox

center = (-6.3622, 106.8272)
G_walk = ox.graph_from_point(center, dist=2500, network_type="walk")
G_drive = ox.graph_from_point(center, dist=2500, network_type="drive")

ox.save_graphml(G_walk, "data/ui_walk.graphml")
ox.save_graphml(G_drive, "data/ui_drive.graphml")

print("Graph berhasil disimpan!")
