
import json
from pathlib import Path
from datetime import datetime, timezone

from .celery_app import celery_app
from pypdf import PdfReader
from docx import Document
from openpyxl import load_workbook
from langchain_text_splitters import RecursiveCharacterTextSplitter
from sklearn.feature_extraction.text import HashingVectorizer


BASE_DIR = Path(__file__).resolve().parent
VECTOR_STORE = BASE_DIR / "vector_store.json"

splitter = RecursiveCharacterTextSplitter(
    chunk_size=500,
    chunk_overlap=50
)

vectorizer = HashingVectorizer(
    n_features=64,
    alternate_sign=False,
    norm="l2"
)


def load_document(path):
    path = Path(path)
    extension = path.suffix.lower()
    records = []

    # PDF loading
    if extension == ".pdf":
        reader = PdfReader(str(path))

        for page_no, page in enumerate(reader.pages, start=1):
            text = page.extract_text() or ""

            if text.strip():
                records.append({
                    "text": text,
                    "page": page_no,
                    "section": "General"
                })

    # DOCX loading
    elif extension == ".docx":
        doc = Document(str(path))
        section = "General"

        for paragraph in doc.paragraphs:
            text = paragraph.text.strip()

            if not text:
                continue

            if paragraph.style.name.startswith("Heading"):
                section = text

            records.append({
                "text": text,
                "page": 1,
                "section": section
            })

    # XLSX loading
    elif extension == ".xlsx":
        workbook = load_workbook(str(path), data_only=True)

        for sheet in workbook.worksheets:
            for row in sheet.iter_rows(values_only=True):
                values = [str(v) for v in row if v is not None]

                if values:
                    records.append({
                        "text": " | ".join(values),
                        "page": 1,
                        "section": sheet.title
                    })

    else:
        raise ValueError(
            f"Unsupported document format: {extension}"
        )

    return records


@celery_app.task(
    bind=True,
    name="task2_async_processing.tasks.ingest_document"
)
def ingest_document(self, path):

    try:
        path = Path(path)

        if not path.exists():
            raise FileNotFoundError(str(path))

        # 1. Load document
        records = load_document(path)

        # 2. Split document into chunks
        chunks = []

        for record in records:
            document_chunks = splitter.split_text(record["text"])

            for content in document_chunks:
                if content.strip():
                    chunks.append({
                        "content": content,
                        "metadata": {
                            "source": path.name,
                            "page": record["page"],
                            "section_heading": record["section"],
                            "created_at": datetime.now(
                                timezone.utc
                            ).isoformat()
                        }
                    })

        # 3. Generate demonstration embeddings
        texts = [chunk["content"] for chunk in chunks]

        vectors = (
            vectorizer.transform(texts)
            if texts else []
        )

        for chunk, vector in zip(chunks, vectors):
            chunk["embedding"] = vector.toarray()[0].tolist()

        # 4. Load existing vector store
        if VECTOR_STORE.exists():
            with open(VECTOR_STORE, "r", encoding="utf-8") as f:
                stored_chunks = json.load(f)
        else:
            stored_chunks = []

        # Replace previous chunks from the same document
        stored_chunks = [
            item for item in stored_chunks
            if item["metadata"]["source"] != path.name
        ]

        # Add newly generated chunks
        stored_chunks.extend(chunks)

        # Save vector store
        with open(VECTOR_STORE, "w", encoding="utf-8") as f:
            json.dump(stored_chunks, f, indent=4)

        return {
            "status": "SUCCESS",
            "file": path.name,
            "chunks": len(chunks),
            "stored_vectors": len(chunks),
            "completed_at": datetime.now(
                timezone.utc
            ).isoformat()
        }

    except Exception as exc:
        self.update_state(
            state="FAILURE",
            meta={"error": str(exc)}
        )
        raise
