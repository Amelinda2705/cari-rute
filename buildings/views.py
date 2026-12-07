import platform

from django.http import JsonResponse

from buildings.models import BikunStop, Building


def buildings_api(request):
    data = list(
        Building.objects.values(
            "id",
            "code",
            "name",
            "faculty",
            "lat",
            "lng"
        )
    )

    return JsonResponse(data, safe=False)


def health_api(request):
    """Info singkat versi runtime + status dependency untuk cek deployment.

    Contoh:
      /api/health                 -> versi paket + jumlah data
      /api/health?route=motor     -> sekalian tes nearest_nodes di graph mobil
    """
    info = {
        "status": "ok",
        "marker": "osmnx-neighbors-2",
        "python": platform.python_version(),
    }

    try:
        import django
        info["django"] = django.get_version()
    except Exception as exc:  # noqa: BLE001
        info["django"] = f"ERROR {type(exc).__name__}: {exc}"

    for module in ("osmnx", "scipy", "sklearn", "networkx"):
        try:
            mod = __import__(module)
            info[module] = getattr(mod, "__version__", "installed")
        except Exception as exc:  # noqa: BLE001
            info[module] = f"ERROR {type(exc).__name__}: {exc}"

    try:
        info["buildings"] = Building.objects.count()
        info["bikun_stops"] = BikunStop.objects.count()
    except Exception as exc:  # noqa: BLE001
        info["database"] = f"ERROR {type(exc).__name__}: {exc}"

    if request.GET.get("route") == "motor":
        try:
            import osmnx as ox
            from routing.services import G_DRIVE

            start = Building.objects.get(code=request.GET.get("from", "REKTORAT"))
            end = Building.objects.get(code=request.GET.get("to", "ASRAMA"))
            start_node = ox.distance.nearest_nodes(G_DRIVE, X=start.lng, Y=start.lat)
            end_node = ox.distance.nearest_nodes(G_DRIVE, X=end.lng, Y=end.lat)
            info["nearest_nodes"] = [int(start_node), int(end_node)]
        except Exception as exc:  # noqa: BLE001
            info["nearest_nodes"] = f"ERROR {type(exc).__name__}: {exc}"

    return JsonResponse(info)
