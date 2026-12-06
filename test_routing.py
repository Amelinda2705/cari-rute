from routing.services import G_WALK, G_DRIVE, route


def test_routing_graphs_are_available():
    assert G_WALK is not None
    assert G_DRIVE is not None
    assert callable(route)
