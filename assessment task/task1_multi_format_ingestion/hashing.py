
import hashlib
import json
from pathlib import Path
from datetime import datetime, timezone

from document_loader import load_document
from chunking import split_text, ROLE_ACCESS

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
OUTPUT_DIR = BASE_DIR / "output"

HASH_FILE = OUTPUT_DIR / "document_hashes.json"
CHUNKS_FILE = OUTPUT_DIR / "chunks.json"

OUTPUT_DIR.mkdir(exist_ok=True)


def calculate_hash(file_path):
    sha256 = hashlib.sha256()

    with open(file_path, "rb") as file:
        for block in iter(lambda: file.read(65536), b""):
            sha256.update(block)

    return sha256.hexdigest()


def load_json(path, default):
    if path.exists():
        with open(path, "r", encoding="utf-8") as file:
            return json.load(file)
    return default


def create_file_chunks(filename):
    path = DATA_DIR / filename
    items = load_document(path)

    chunks = []

    for item in items:
        for number, text in enumerate(
            split_text(item["text"]), start=1
        ):
            now = datetime.now(timezone.utc).isoformat()

            chunks.append({
                "chunk_id": (
                    f"{filename}_{item['page_or_section']}_{number}"
                ),
                "text": text,
                "metadata": {
                    "source": filename,
                    "page_or_section": item["page_or_section"],
                    "created_date": now,
                    "last_synced_at": now,
                    "allowed_roles": ROLE_ACCESS.get(
                        filename, ["employee"]
                    ),
                    "extraction_method": item["extraction_method"]
                }
            })

    return chunks


def run_incremental_ingestion():

    hashes = load_json(HASH_FILE, {})
    all_chunks = load_json(CHUNKS_FILE, [])

    indexed = 0
    skipped = 0

    files = [
        "company_policy.pdf",
        "it_security_policy.pdf",
        "employee_handbook.docx",
        "employee_data.xlsx"
    ]

    for filename in files:

        path = DATA_DIR / filename

        if not path.exists():
            print(f"Missing file: {filename}")
            continue

        current_hash = calculate_hash(path)
        previous_hash = hashes.get(filename)

        if current_hash == previous_hash:
            print(f"UNCHANGED - SKIPPED: {filename}")
            skipped += 1
            continue

        print(f"CHANGED - RE-INDEXING: {filename}")

        new_chunks = create_file_chunks(filename)

        # Remove old chunks for this file
        all_chunks = [
            chunk for chunk in all_chunks
            if chunk["metadata"]["source"] != filename
        ]

        # Add new chunks
        all_chunks.extend(new_chunks)

        hashes[filename] = current_hash
        indexed += 1

        print(f"  New chunks: {len(new_chunks)}")

    with open(HASH_FILE, "w", encoding="utf-8") as file:
        json.dump(hashes, file, indent=2)

    with open(CHUNKS_FILE, "w", encoding="utf-8") as file:
        json.dump(all_chunks, file, indent=2, ensure_ascii=False)

    print("\nINGESTION SUMMARY")
    print(f"Files indexed: {indexed}")
    print(f"Files skipped: {skipped}")
    print(f"Total chunks: {len(all_chunks)}")


if __name__ == "__main__":
    run_incremental_ingestion()
