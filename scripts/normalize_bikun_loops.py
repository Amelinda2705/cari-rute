"""Normalisasi data halte Bikun menjadi loop satu arah penuh.

Bikun UI berangkat dari Asrama, melewati Menwa dan Stasiun UI, mengelilingi
kampus, lalu kembali lewat Stasiun UI dan Menwa ke Asrama. Data lama hanya
memuat satu kali Stasiun UI/Menwa, sehingga perjalanan dari Asrama ke Menwa
atau menuju Stasiun UI bisa dipaksa memutar satu putaran penuh.

Script ini menambahkan kemunculan kedua halte tersebut tanpa mengubah
koordinat/node yang sudah ada. Jalankan sekali dari root project:

    python scripts/normalize_bikun_loops.py
"""

import csv
import json
import os
import sys
from pathlib import Path

import django

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(BASE_DIR)

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "cari_rute.settings")
django.setup()

from buildings.models import BikunStop  # noqa: E402


TARGETS = {
    "Biru": [
        "Menwa",
        "Stasiun Universitas Indonesia",
        "Fakultas Psikologi",
        "Fakultas Ilmu Sosial dan Ilmu Politik",
        "Fakultas Ilmu Pengetahuan Budaya",
        "Fakultas Ekonomi dan Bisnis",
        "Fakultas Teknik",
        "Vokasi",
        "Pusgiwa",
        "Fakultas Farmasi",
        "Balai Sidang",
        "Balairung",
        "Stasiun Pondok Cina",
        "Masjid UI",
        "Fakultas Hukum",
        "Stasiun Universitas Indonesia",
        "Menwa",
        "Asrama Mahasiswa UI",
    ],
    "Merah": [
        "Menwa",
        "Stasiun Universitas Indonesia",
        "Fakultas Hukum",
        "Stasiun Pondok Cina",
        "Rumpun Ilmu Kesehatan",
        "Fakultas Kesehatan Masyarakat",
        "Rumah Sakit UI",
        "Fakultas Ilmu Keperawatan",
        "Fakultas Matematika dan Ilmu Pengetahuan Alam",
        "Sarana Olahraga",
        "Vokasi",
        "Fakultas Teknik",
        "Fakultas Ekonomi dan Bisnis",
        "Fakultas Ilmu Pengetahuan Budaya",
        "Fakultas Ilmu Sosial dan Ilmu Politik",
        "Fakultas Psikologi",
        "Stasiun Universitas Indonesia",
        "Menwa",
        "Asrama Mahasiswa UI",
    ],
}


def main():
    for line, target_names in TARGETS.items():
        existing = list(
            BikunStop.objects.filter(line=line).order_by("order")
        )
        by_name = {}

        for stop in existing:
            by_name.setdefault(stop.name, []).append(stop)

        used_ids = set()

        for order, name in enumerate(target_names, start=1):
            available = [
                stop
                for stop in by_name.get(name, [])
                if stop.id not in used_ids
            ]

            if available:
                stop = available[0]
                stop.order = order
                stop.save(update_fields=["order"])
            else:
                source = by_name[name][0]
                stop = BikunStop.objects.create(
                    name=source.name,
                    line=source.line,
                    order=order,
                    lat=source.lat,
                    lng=source.lng,
                    node_id=source.node_id,
                )
                by_name.setdefault(name, []).append(stop)

            used_ids.add(stop.id)
            print(f"{line} {order:>2}: {stop.name}")

        BikunStop.objects.filter(line=line).exclude(
            id__in=used_ids
        ).delete()

    write_csv()
    write_initial_data()
    print("Selesai.")


def write_csv():
    path = os.path.join(BASE_DIR, "data", "halte_bikun_data.csv")

    with open(path, "w", encoding="utf-8", newline="") as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow(["name", "line", "order", "lat", "lng", "node_id"])

        for stop in BikunStop.objects.order_by("line", "order"):
            writer.writerow([
                stop.name,
                stop.line,
                stop.order,
                stop.lat,
                stop.lng,
                stop.node_id or "",
            ])


def write_initial_data():
    path = Path(os.path.join(BASE_DIR, "data", "initial_data.json"))

    text = path.read_text(encoding="utf-8")

    entries = []

    for stop in BikunStop.objects.order_by("line", "order"):
        entries.append(
            "{\n"
            f'  "model": "buildings.bikunstop",\n'
            f'  "pk": {stop.id},\n'
            '  "fields": {\n'
            f'    "name": {json.dumps(stop.name)},\n'
            f'    "line": {json.dumps(stop.line)},\n'
            f'    "order": {stop.order},\n'
            f'    "lat": {stop.lat},\n'
            f'    "lng": {stop.lng},\n'
            f'    "node_id": {stop.node_id}\n'
            '  }\n'
            '}'
        )

    first = text.index('{\n  "model": "buildings.bikunstop"')
    end = text.index("]", first)
    text = text[:first] + ",\n".join(entries) + "\n" + text[end:]

    path.write_text(text, encoding="utf-8")


if __name__ == "__main__":
    main()
