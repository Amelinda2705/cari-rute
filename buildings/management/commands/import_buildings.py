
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
                defaults = {
                    "name": row["name"],
                    "faculty": row["faculty"],
                    "lat": float(row["lat"]),
                    "lng": float(row["lng"]),
                }

                # CSV lama tidak menyimpan node graph. Jangan timpa node yang
                # sudah ada di fixture dengan NULL saat seeding.
                for field in ("walk_node_id", "drive_node_id"):
                    value = (row.get(field) or "").strip()
                    if value:
                        defaults[field] = int(value)

                Building.objects.update_or_create(
                    code=row["code"],
                    defaults=defaults,
                )
                count += 1

        self.stdout.write(
            self.style.SUCCESS(
                f"Successfully imported {count} buildings"
            )
        )
