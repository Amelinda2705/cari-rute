from routing.services import G_WALK, G_DRIVE, route

nodes = list(G_WALK.nodes)

start = nodes[0]
end = nodes[10]

path_walk, distance_walk = route(G_WALK, start, end)
print("======WALK========")
print("Start: ", start)
print("End: ", end)
print("Path: ", path_walk)
print("Distance: ", distance_walk, "meter")

nodes = list(G_DRIVE.nodes)

path_drive, distance_drive = route(G_DRIVE, start, end)

print("=========MOTORBIKE====")
print("Start: ", start)
print("End: ", end)
print("Path: ", path_drive)
print("Distance: ", distance_drive, "meter")

print("========= CAR =========")

path_car, distance_car = route(
    G_DRIVE,
    start,
    end
)

print("Start:", start)
print("End:", end)
print("Path:", path_car)
print("Distance:", distance_car, "meter")