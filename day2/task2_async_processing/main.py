
from pathlib import Path
from uuid import uuid4

from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.responses import JSONResponse
from celery.result import AsyncResult

from task2_async_processing.celery_app import celery_app
from task2_async_processing.tasks import ingest_document

from .celery_app import celery_app
from .tasks import ingest_document


app = FastAPI(
    title="Week 5 Day 2 - Async Document Ingestion"
)

BASE_DIR = Path(__file__).resolve().parent
UPLOAD_DIR = BASE_DIR / "uploads"

UPLOAD_DIR.mkdir(exist_ok=True)

ALLOWED_EXTENSIONS = {".pdf", ".docx", ".xlsx"}


@app.get("/")
def home():
    return {
        "message": "Async Document Ingestion API is running"
    }


@app.post("/ingest", status_code=202)
async def upload_document(file: UploadFile = File(...)):

    extension = Path(file.filename).suffix.lower()

    if extension not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail="Only PDF, DOCX and XLSX files are supported"
        )

    filename = f"{uuid4().hex}_{Path(file.filename).name}"
    file_path = UPLOAD_DIR / filename

    content = await file.read()

    with open(file_path, "wb") as f:
        f.write(content)

    # Queue the background task
    task = ingest_document.delay(str(file_path))

    return JSONResponse(
        status_code=202,
        content={"task_id": task.id}
    )


@app.get("/ingest/{task_id}")
def get_ingestion_status(task_id: str):

    task = AsyncResult(task_id, app=celery_app)

    response = {"status": task.state}

    if task.state == "SUCCESS":
        response["result"] = task.result

    elif task.state == "FAILURE":
        response["error"] = str(task.result)

    return response
