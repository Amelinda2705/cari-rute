from routing.services import (
    find_bikun_trip,
    get_nearest_bikun_stops_by_route,
)


def test_bikun_helpers_are_available():
    assert callable(get_nearest_bikun_stops_by_route)
    assert callable(find_bikun_trip)
