"""
WSGI config for cari_rute project.

It exposes the WSGI callable as a module-level variable named ``application``.

For more information on this file, see
https://docs.djangoproject.com/en/6.1/howto/deployment/wsgi/
"""

import os
import traceback
from pathlib import Path

from django.core.wsgi import get_wsgi_application

# Kalau berjalan di Railway, paksa pakai settings production. Ini pengaman
# kalau variabel DJANGO_SETTINGS_MODULE lupa/salah di-set di dashboard.
_on_railway = any(
    os.environ.get(name)
    for name in ("RAILWAY_ENVIRONMENT", "RAILWAY_PROJECT_ID", "RAILWAY_SERVICE_ID")
)
_current_settings = os.environ.get("DJANGO_SETTINGS_MODULE")
if _on_railway and _current_settings in (None, "", "cari_rute.settings"):
    os.environ["DJANGO_SETTINGS_MODULE"] = "cari_rute.settings_production"

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "cari_rute.settings")

application = get_wsgi_application()


def _bootstrap_database():
    """Siapkan database SQLite sekali saat container pertama kali jalan.

    Deployment Railway memakai filesystem sementara, jadi db.sqlite3 tidak
    ikut dari repo. Migrasi dan data awal dijalankan otomatis supaya aplikasi
    tidak bergantung pada start command di dashboard.
    """
    from django.conf import settings
    from django.core.management import call_command

    call_command("migrate", interactive=False, verbosity=0)

    from buildings.models import Building

    if Building.objects.exists():
        return

    call_command(
        "loaddata",
        str(Path(settings.BASE_DIR) / "data" / "initial_data.json"),
        verbosity=0,
    )
    call_command("import_buildings", verbosity=0)
    print("[bootstrap] database siap dan data awal sudah dimuat", flush=True)


if _on_railway:
    try:
        _bootstrap_database()
    except Exception:
        # Jangan gagalkan boot; error tetap tercatat di Deploy Logs Railway.
        traceback.print_exc()
