"""
WSGI config for cari_rute project.

It exposes the WSGI callable as a module-level variable named ``application``.

For more information on this file, see
https://docs.djangoproject.com/en/6.1/howto/deployment/wsgi/
"""

import os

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
