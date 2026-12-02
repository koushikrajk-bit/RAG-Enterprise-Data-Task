
import os
import ssl
from celery import Celery

REDIS_URL = os.getenv("REDIS_URL")

if not REDIS_URL:
    raise RuntimeError("REDIS_URL is not configured.")

celery_app = Celery(
    "document_ingestion",
    broker=REDIS_URL,
    backend=REDIS_URL,
    include=[
        "task1_multi_format_ingestion.ingestion_tasks"
    ]
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="Asia/Kolkata",
    enable_utc=True,
    task_track_started=True,

    broker_use_ssl={
        "ssl_cert_reqs": ssl.CERT_REQUIRED
    },

    redis_backend_use_ssl={
        "ssl_cert_reqs": ssl.CERT_REQUIRED
    }
)
