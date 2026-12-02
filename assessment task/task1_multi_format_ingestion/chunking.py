
import json
from pathlib import Path
from datetime import datetime, timezone

from document_loader import load_document

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
OUTPUT_DIR = BASE_DIR / "output"

OUTPUT_DIR.mkdir(exist_ok=True)

CHUNK_SIZE = 150
OVERLAP = 30

# Role permissions for each source
ROLE_ACCESS = {
    "company_policy.pdf": ["employee", "hr"],
    "it_security_policy.pdf": ["employee", "hr"],
    "employee_handbook.docx": ["employee", "hr"],
    "employee_data.xlsx": ["hr"]
}


def split_text(text, chunk_size=CHUNK_SIZE, overlap=OVERLAP):
    words = text.split()
    chunks = []

    if not words:
        return chunks

    start = 0

    while start < len(words):
        end = min(start + chunk_size, len(words))
        chunks.append(" ".join(words[start:end]))

        if end == len(words):
            break

        start = end - overlap

    return chunks


def create_chunks():
    all_chunks = []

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

        print(f"Processing: {filename}")

        items = load_document(path)

        for item in items:
            text_chunks = split_text(item["text"])

            for chunk_number, chunk_text in enumerate(
                text_chunks, start=1
            ):
                all_chunks.append({
                    "chunk_id": (
                        f"{filename}_"
                        f"{item['page_or_section']}_"
                        f"{chunk_number}"
                    ),
                    "text": chunk_text,
                    "metadata": {
                        "source": item["source"],
                        "page_or_section": item["page_or_section"],
                        "created_date": datetime.now(
                            timezone.utc
                        ).isoformat(),
                        "last_synced_at": datetime.now(
                            timezone.utc
                        ).isoformat(),
                        "allowed_roles": ROLE_ACCESS.get(
                            filename, ["employee"]
                        ),
                        "extraction_method": item[
                            "extraction_method"
                        ]
                    }
                })

    output_file = OUTPUT_DIR / "chunks.json"

    with open(output_file, "w", encoding="utf-8") as file:
        json.dump(all_chunks, file, indent=2, ensure_ascii=False)

    print("\nCHUNKING COMPLETED")
    print(f"Total chunks: {len(all_chunks)}")
    print(f"Output: {output_file}")


if __name__ == "__main__":
    create_chunks()
