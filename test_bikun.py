from routing.services import get_nearest_bikun_stops

stops = get_nearest_bikun_stops(
    -6.3615,
    106.8325
)

for stop in stops:
    print(stop.name, stop.line, stop.order)