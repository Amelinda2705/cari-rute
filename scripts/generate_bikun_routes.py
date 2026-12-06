
import os
import sys
import json
import django

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(BASE_DIR)

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "cari_rute.settings")
django.setup()

from buildings.models import BikunStop
from routing.services import get_bikun_geometry

features = []

lines = BikunStop.objects.order_by().values_list(
    "line", flat=True
).distinct()

for line in lines:
    stops = list(
        BikunStop.objects.filter(line=line).order_by("order")
    )

    if not stops:
        continue

    print(f"Memproses jalur {line}...")

    # Bikun satu arah dan berputar: segmen terakhir kembali ke halte pertama.
    segments = list(zip(stops, stops[1:] + [stops[0]]))

    for start, end in segments:
        try:
            coordinates = get_bikun_geometry([start, end])
        except Exception as error:
            print(
                f"Tidak ada jalur: {start.name} -> {end.name} ({error})"
            )
            continue

        features.append({
            "type": "Feature",
            "properties": {
                "line": line,
                "from_stop": start.name,
                "to_stop": end.name,
                "from_order": start.order,
                "to_order": end.order,
                "from_id": start.id,
                "to_id": end.id,
                "geometry_source": "OSM_bikun_loop"
            },
            "geometry": {
                "type": "LineString",
                "coordinates": [
                    [lng, lat] for lat, lng in coordinates
                ]
            }
        })

output = {
    "type": "FeatureCollection",
    "features": features
}

output_path = os.path.join(
    BASE_DIR, "data", "bikun_routes.geojson"
)

with open(output_path, "w", encoding="utf-8") as file:
    json.dump(output, file, indent=2, ensure_ascii=False)

print(f"Berhasil membuat: {output_path}")
print(f"Total segmen: {len(features)}")
