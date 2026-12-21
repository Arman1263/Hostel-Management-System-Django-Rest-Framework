import os


if not os.getenv("DJANGO_IN_DOCKER"):
    os.environ.setdefault("DB_ENGINE", "sqlite")
