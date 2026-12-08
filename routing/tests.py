from django.test import SimpleTestCase

from routing.services import (
    G_DRIVE,
    G_WALK,
    find_bikun_trip,
    get_nearest_bikun_stops_by_route,
    route,
)


class RoutingGraphTests(SimpleTestCase):
    def test_graphs_are_loaded(self):
        self.assertIsNotNone(G_WALK)
        self.assertIsNotNone(G_DRIVE)
        self.assertGreater(G_WALK.number_of_nodes(), 0)
        self.assertGreater(G_DRIVE.number_of_nodes(), 0)

    def test_route_helper_is_callable(self):
        self.assertTrue(callable(route))

    def test_bikun_helpers_are_callable(self):
        self.assertTrue(callable(find_bikun_trip))
        self.assertTrue(callable(get_nearest_bikun_stops_by_route))
