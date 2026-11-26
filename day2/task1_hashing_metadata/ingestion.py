
import hashlib
import json
from pathlib import Path
from datetime import datetime, timezone

from pypdf import PdfReader
from docx import Document as DocxDocument
from openpyxl import load_workbook
from langchain_text_splitters import RecursiveCharacterTextSplitter


# --------------------------------------------------
# CONFIGURATION
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"

REGISTRY_FILE = Path(__file__).parent / "index_registry.json"
CHUNKS_FILE = Path(__file__).parent / "indexed_chunks.json"

SUPPORTED_EXTENSIONS = {".pdf", ".docx", ".xlsx"}

splitter = RecursiveCharacterTextSplitter(
    chunk_size=500,
    chunk_overlap=50
)


# --------------------------------------------------
# 1. SHA-256 FILE HASH
# --------------------------------------------------

def file_hash(path):
    sha256 = hashlib.sha256()

    with open(path, "rb") as file:
        for block in iter(lambda: file.read(4096), b""):
            sha256.update(block)

    return sha256.hexdigest()


# --------------------------------------------------
# 2. LOAD INDEX REGISTRY
# --------------------------------------------------

def load_registry():
    if REGISTRY_FILE.exists():
        with open(REGISTRY_FILE, "r", encoding="utf-8") as file:
            return json.load(file)

    return {}


def save_registry(registry):
    with open(REGISTRY_FILE, "w", encoding="utf-8") as file:
        json.dump(registry, file, indent=4)


# --------------------------------------------------
# 3. CHECK WHETHER RE-INDEXING IS REQUIRED
# --------------------------------------------------

def needs_reindex(path):
    registry = load_registry()

    name = Path(path).name

    if name not in registry:
        return True

    current_hash = file_hash(path)
    previous_hash = registry[name]["hash"]

    return current_hash != previous_hash


# --------------------------------------------------
# 4. EXTRACT PDF CONTENT
# --------------------------------------------------

def extract_pdf(path):
    reader = PdfReader(path)

    records = []
    current_section = "General"

    for page_number, page in enumerate(reader.pages, start=1):
        content = page.extract_text() or ""

        for line in content.splitlines():
            line = line.strip()

            if not line:
                continue

            if "Policy" in line or "Leave" in line:
                current_section = line

            records.append({
                "text": line,
                "page": page_number,
                "section": current_section
            })

    return records, len(reader.pages)


# --------------------------------------------------
# 5. EXTRACT DOCX CONTENT
# --------------------------------------------------

def extract_docx(path):
    document = DocxDocument(path)

    records = []
    current_section = "General"

    for paragraph in document.paragraphs:
        text = paragraph.text.strip()

        if not text:
            continue

        if paragraph.style.name.startswith("Heading"):
            current_section = text

        records.append({
            "text": text,
            "page": 1,
            "section": current_section
        })

    for table in document.tables:
        for row in table.rows:
            text = " | ".join(cell.text for cell in row.cells)

            records.append({
                "text": text,
                "page": 1,
                "section": current_section
            })

    # DOCX does not expose reliable physical page boundaries
    return records, 1


# --------------------------------------------------
# 6. EXTRACT XLSX CONTENT
# --------------------------------------------------

def extract_xlsx(path):
    workbook = load_workbook(path, data_only=True)

    records = []

    for sheet in workbook.worksheets:
        for row in sheet.iter_rows(values_only=True):

            values = [
                str(value)
                for value in row
                if value is not None
            ]

            if not values:
                continue

            records.append({
                "text": " | ".join(values),
                "page": 1,
                "section": sheet.title
            })

    return records, len(workbook.worksheets)


# --------------------------------------------------
# 7. EXTRACT DOCUMENT
# --------------------------------------------------

def extract_document(path):
    extension = Path(path).suffix.lower()

    if extension == ".pdf":
        return extract_pdf(path)

    elif extension == ".docx":
        return extract_docx(path)

    elif extension == ".xlsx":
        return extract_xlsx(path)

    else:
        raise ValueError(f"Unsupported file: {extension}")


# --------------------------------------------------
# 8. CREATE CHUNKS WITH METADATA
# --------------------------------------------------

def create_chunks(path, records, created_date):

    chunks = []

    for record in records:

        text_parts = splitter.split_text(record["text"])

        for text in text_parts:

            chunks.append({
                "content": text,
                "metadata": {
                    "source": Path(path).name,
                    "page": record["page"],
                    "section_heading": record["section"],
                    "creation_date": created_date
                }
            })

    return chunks


# --------------------------------------------------
# 9. SAVE ALL INDEXED CHUNKS
# --------------------------------------------------

def save_chunks(all_chunks):
    with open(CHUNKS_FILE, "w", encoding="utf-8") as file:
        json.dump(all_chunks, file, indent=4, ensure_ascii=False)


# --------------------------------------------------
# 10. INGEST DOCUMENTS
# --------------------------------------------------

def ingest_document(path):

    path = Path(path)
    name = path.name

    registry = load_registry()

    if not path.exists():
        print(f"{name} -> file not found")
        return

    current_hash = file_hash(path)

    # Skip unchanged files
    if not needs_reindex(path):

        print(f"{name} unchanged -> skipped")
        return

    print(f"{name} changed/new -> processing")

    records, pages = extract_document(path)

    # Preserve original creation date on subsequent syncs
    created_date = registry.get(name, {}).get(
        "created_date",
        datetime.fromtimestamp(
            path.stat().st_ctime,
            tz=timezone.utc
        ).isoformat()
    )

    chunks = create_chunks(path, records, created_date)

    # Load existing chunks belonging to other files
    if CHUNKS_FILE.exists():
        with open(CHUNKS_FILE, "r", encoding="utf-8") as file:
            all_chunks = json.load(file)
    else:
        all_chunks = []

    # Replace only this document's chunks
    all_chunks = [
        chunk for chunk in all_chunks
        if chunk["metadata"]["source"] != name
    ]

    all_chunks.extend(chunks)

    save_chunks(all_chunks)

    # Update registry
    registry[name] = {
        "hash": current_hash,
        "file_name": name,
        "pages": pages,
        "created_date": created_date,
        "last_synced_at": datetime.now(timezone.utc).isoformat()
    }

    save_registry(registry)

    print(
        f"{name} -> re-indexed "
        f"({len(chunks)} chunks)"
    )


# --------------------------------------------------
# 11. MAIN EXECUTION
# --------------------------------------------------

def main():

    print("=" * 60)
    print("TASK 1 - DOCUMENT HASHING AND INCREMENTAL INDEXING")
    print("=" * 60)

    for path in sorted(DATA_DIR.iterdir()):

        if path.is_file() and path.suffix.lower() in SUPPORTED_EXTENSIONS:
            ingest_document(path)

    print("\nIndexing completed!")

    registry = load_registry()

    print("\nINDEX REGISTRY SUMMARY")

    for name, details in registry.items():
        print(
            f"{name} | Pages: {details['pages']} | "
            f"Last synced: {details['last_synced_at']}"
        )


if __name__ == "__main__":
    main()
