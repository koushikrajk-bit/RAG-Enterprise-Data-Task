
import os
import ssl
from pathlib import Path

from celery import Celery
from dotenv import load_dotenv

# Load .env from the Day 2 root folder
BASE_DIR = Path(__file__).resolve().parents[1]
load_dotenv(BASE_DIR / ".env")

REDIS_URL = os.getenv("REDIS_URL")

if not REDIS_URL:
    raise ValueError("REDIS_URL is missing from .env")

celery_app = Celery(
    "week5_day2",
    broker=REDIS_URL,
    backend=REDIS_URL,
    include=["task2_async_processing.tasks"]
)

celery_app.conf.update(
    task_serializer="json",
    result_serializer="json",
    accept_content=["json"],
    result_expires=3600,
    worker_prefetch_multiplier=1,
    task_track_started=True,

    # Secure Redis SSL configuration
    broker_use_ssl={
        "ssl_cert_reqs": ssl.CERT_REQUIRED
    },
    redis_backend_use_ssl={
        "ssl_cert_reqs": ssl.CERT_REQUIRED
    }
)
