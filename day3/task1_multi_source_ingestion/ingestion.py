
import hashlib
import json
import time
from pathlib import Path
from datetime import datetime, timezone, date

import pymupdf as fitz
import pandas as pd
from langchain_text_splitters import RecursiveCharacterTextSplitter


# --------------------------------------------------
# PATHS AND CONFIGURATION
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = BASE_DIR / "data"
OUTPUT_DIR = BASE_DIR / "task1_multi_source_ingestion" / "output"

REGISTRY_FILE = OUTPUT_DIR / "index_registry.json"
CHUNKS_FILE = OUTPUT_DIR / "indexed_chunks.json"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

CHUNK_SIZE = 1000
CHUNK_OVERLAP = 50


# --------------------------------------------------
# HASHING
# --------------------------------------------------

def calculate_hash(file_path):
    sha256 = hashlib.sha256()

    with open(file_path, "rb") as file:
        for block in iter(lambda: file.read(4096), b""):
            sha256.update(block)

    return sha256.hexdigest()


def load_json(path, default):
    if path.exists():
        with open(path, "r", encoding="utf-8") as file:
            return json.load(file)
    return default


def save_json(path, data):
    with open(path, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=2, ensure_ascii=False)


# --------------------------------------------------
# DAY 1 STYLE PDF DOCUMENT LOADER
# --------------------------------------------------

def load_document(path):
    """
    Load PDF pages using the same record structure
    as the Day 1 unified document loader.
    """

    path = Path(path)

    if not path.exists():
        raise FileNotFoundError(path)

    if path.suffix.lower() != ".pdf":
        raise ValueError("This loader supports PDF files.")

    records = []

    document = fitz.open(path)

    for page_number, page in enumerate(document, start=1):
        text = page.get_text("text").strip()

        if text:
            records.append({
                "text": text,
                "source": path.name,
                "page_or_section": f"Page {page_number}"
            })

    document.close()

    return records


# --------------------------------------------------
# PDF TO CHUNKS
# --------------------------------------------------

def process_pdf(file_path, file_hash):
    records = load_document(file_path)
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP
    )

    chunks = []

    for record in records:
        text_chunks = splitter.split_text(record["text"])

        for index, text in enumerate(text_chunks, start=1):
            chunks.append({
                "content": text,
                "metadata": {
                    "source": record["source"],
                    "source_type": "PDF",
                    "page": record["page_or_section"],
                    "section_heading": f"PDF Chunk {index}",
                    "creation_date": date.today().isoformat(),
                    "file_hash": file_hash
                }
            })

    return chunks, len(records)


# --------------------------------------------------
# CSV ROWS TO TEXT CHUNKS
# --------------------------------------------------

def process_csv(file_path, file_hash):
    dataframe = pd.read_csv(file_path)

    chunks = []

    for row_number, row in dataframe.iterrows():

        row_text = "; ".join(
            f"{column}: {value}"
            for column, value in row.items()
        )

        chunks.append({
            "content": row_text,
            "metadata": {
                "source": file_path.name,
                "source_type": "CSV",
                "page": 1,
                "section_heading": f"Row {row_number + 1}",
                "row_number": row_number + 1,
                "creation_date": date.today().isoformat(),
                "file_hash": file_hash
            }
        })

    return chunks, len(dataframe)


# --------------------------------------------------
# INCREMENTAL MULTI-SOURCE INGESTION
# --------------------------------------------------

def run_ingestion():

    start_time = time.time()

    registry = load_json(REGISTRY_FILE, {})
    existing_chunks = load_json(CHUNKS_FILE, [])

    # Remove old chunks for files that will be reprocessed.
    final_chunks = list(existing_chunks)

    pdf_count = 0
    csv_count = 0
    skipped_count = 0

    pdf_files = sorted(DATA_DIR.glob("*.pdf"))
    csv_files = sorted(DATA_DIR.glob("*.csv"))

    print("=" * 60)
    print("TASK 1 - MULTI-SOURCE DOCUMENT INGESTION")
    print("=" * 60)

    for file_path in pdf_files + csv_files:

        file_name = file_path.name
        file_hash = calculate_hash(file_path)

        # Skip unchanged files.
        if (
            file_name in registry
            and registry[file_name]["file_hash"] == file_hash
        ):
            print(f"Skipped (unchanged): {file_name}")
            skipped_count += 1
            continue

        print(f"\nProcessing: {file_name}")

        # Remove previous chunks belonging to this source.
        final_chunks = [
            chunk for chunk in final_chunks
            if chunk["metadata"]["source"] != file_name
        ]

        if file_path.suffix.lower() == ".pdf":

            new_chunks, page_count = process_pdf(
                file_path, file_hash
            )

            pdf_count += len(new_chunks)

            print("Source type: PDF")
            print("Pages:", page_count)
            print("Chunks:", len(new_chunks))

        elif file_path.suffix.lower() == ".csv":

            new_chunks, row_count = process_csv(
                file_path, file_hash
            )

            csv_count += len(new_chunks)

            print("Source type: CSV")
            print("Rows:", row_count)
            print("Chunks:", len(new_chunks))

        final_chunks.extend(new_chunks)

        registry[file_name] = {
            "file_hash": file_hash,
            "chunk_count": len(new_chunks),
            "last_synced_at": datetime.now(
                timezone.utc
            ).isoformat()
        }

    # Save updated index and registry.
    save_json(CHUNKS_FILE, final_chunks)
    save_json(REGISTRY_FILE, registry)

    elapsed = time.time() - start_time

    print("\n" + "=" * 60)
    print("INGESTION SUMMARY")
    print("=" * 60)

    print("PDF chunks processed:", pdf_count)
    print("CSV chunks processed:", csv_count)
    print("Skipped (unchanged):", skipped_count)
    print("Total indexed chunks:", len(final_chunks))
    print(f"Time: {elapsed:.2f} seconds")

    print("\nSaved:", CHUNKS_FILE)
    print("Saved:", REGISTRY_FILE)


if __name__ == "__main__":
    run_ingestion()
