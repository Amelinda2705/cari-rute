import csv
from django.core.management.base import BaseCommand
from buildings.models import Building

class Command(BaseCommand):
    help = "Import building data from CSV"

    def handle(self, *args, **kwargs):
        with open(
            "data/buildings.csv",
            newline="",
            encoding="utf-8",
        ) as file: 

            reader = csv.DictReader(file)

            for row in reader:
                Building.objects.update_or_create(
                    code=row["code"],
                    defaults={
                        "name": row["name"],
                        "faculty": row["faculty"],
                        "lat": row["lat"],
                        "lng": row["lng"],
                    }
                )

        self.stdout.write(
            self.style.SUCCESS(
                "Building data imported"
            )
        )