
import sys
from pathlib import Path

# Add task1 folder to Python import path
TASK_DIR = Path(__file__).resolve().parent

if str(TASK_DIR) not in sys.path:
    sys.path.insert(0, str(TASK_DIR))

from task1_multi_format_ingestion.celery_app import celery_app
from hashing import run_incremental_ingestion


@celery_app.task(name="ingest_documents")
def ingest_documents():
    run_incremental_ingestion()

    return {
        "status": "completed",
        "message": "Document ingestion completed successfully."
    }
