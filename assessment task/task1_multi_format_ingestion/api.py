
from fastapi import FastAPI, HTTPException

from task1_multi_format_ingestion.ingestion_tasks import (
    ingest_documents
)

app = FastAPI(
    title="Enterprise Document Ingestion API",
    description="Asynchronous document ingestion using Celery and Redis",
    version="1.0.0"
)


@app.get("/")
def home():
    return {
        "message": "Enterprise Document Ingestion API is running",
        "status": "healthy"
    }


@app.post("/ingest")
def start_ingestion():
    try:
        task = ingest_documents.delay()

        return {
            "message": "Ingestion task submitted successfully",
            "task_id": task.id,
            "status": "queued"
        }

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=str(error)
        )


@app.get("/ingest/status/{task_id}")
def ingestion_status(task_id: str):
    task = ingest_documents.AsyncResult(task_id)

    return {
        "task_id": task_id,
        "status": task.status,
        "result": task.result if task.ready() else None
    }
