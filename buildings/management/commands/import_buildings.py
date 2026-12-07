
import csv
from pathlib import Path

from django.conf import settings
from django.core.management.base import BaseCommand
from buildings.models import Building


class Command(BaseCommand):
    help = "Import building data from CSV"

    def handle(self, *args, **options):
        csv_path = Path(settings.BASE_DIR) / "data" / "buildings.csv"

        if not csv_path.exists():
            self.stdout.write(
                self.style.ERROR("buildings.csv not found")
            )
            return

        with csv_path.open("r", encoding="utf-8-sig") as file:
            reader = csv.DictReader(file)

            count = 0

            for row in reader:
                Building.objects.update_or_create(
                    code=row["code"],
                    defaults={
                        "name": row["name"],
                        "faculty": row["faculty"],
                        "lat": float(row["lat"]),
                        "lng": float(row["lng"]),
                        "walk_node_id": int(row["walk_node_id"])
                            if row["walk_node_id"] else None,
                        "drive_node_id": int(row["drive_node_id"])
                            if row["drive_node_id"] else None,
                    }
                )
                count += 1

        self.stdout.write(
            self.style.SUCCESS(
                f"Successfully imported {count} buildings"
            )
        )
