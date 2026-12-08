import os

from .settings import *  # noqa: F403, F405

DEBUG = False

ALLOWED_HOSTS = [
    host.strip()
    for host in os.environ.get("ALLOWED_HOSTS", "*").split(",")
    if host.strip()
]

SECRET_KEY = os.environ.get(
    "SECRET_KEY",
    "django-insecure-change-me-for-production",
)

# Railway menerminasi TLS di proxy, jadi Django perlu tahu request aslinya HTTPS.
SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")

# Domain publik Railway (mis. carirute.up.railway.app) dipakai untuk validasi
# CSRF saat login admin atau request POST.
_public_domain = os.environ.get("RAILWAY_PUBLIC_DOMAIN")
_trusted_origins = os.environ.get("CSRF_TRUSTED_ORIGINS", "")
if _trusted_origins:
    CSRF_TRUSTED_ORIGINS = [
        origin.strip() for origin in _trusted_origins.split(",") if origin.strip()
    ]
elif _public_domain:
    CSRF_TRUSTED_ORIGINS = [f"https://{_public_domain}"]
else:
    CSRF_TRUSTED_ORIGINS = []

# Di Railway filesystem bersifat sementara. DB_PATH bisa diarahkan ke volume
# kalau nanti butuh data yang benar-benar persisten.
DATABASES["default"]["NAME"] = os.environ.get("DB_PATH", BASE_DIR / "db.sqlite3")  # noqa: F405

STATIC_ROOT = BASE_DIR / "staticfiles"
STORAGES = {
    "default": {
        "BACKEND": "django.core.files.storage.FileSystemStorage",
    },
    "staticfiles": {
        "BACKEND": "whitenoise.storage.CompressedManifestStaticFilesStorage",
    },
}

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "whitenoise.middleware.WhiteNoiseMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

# Tanpa ini, error 500 tidak muncul di tab Logs Railway karena Django hanya
# mengirim traceback ke admin lewat email.
LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "handlers": {
        "console": {"class": "logging.StreamHandler"},
    },
    "loggers": {
        "django.request": {
            "handlers": ["console"],
            "level": "ERROR",
            "propagate": False,
        },
    },
}

