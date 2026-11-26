
import json
import time
import threading
import re
from pathlib import Path
from datetime import datetime, timezone, timedelta

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
METADATA_FILE = BASE_DIR / "document_metadata.json"

FRESHNESS_HOURS = 24

# Document access permissions
DOCUMENT_ROLES = {
    "employee_handbook.txt": ["employee", "hr"],
    "hr_salary_policy.txt": ["hr"]
}


def load_metadata():
    if METADATA_FILE.exists():
        return json.loads(
            METADATA_FILE.read_text(encoding="utf-8")
        )
    return {}


def save_metadata(metadata):
    METADATA_FILE.write_text(
        json.dumps(metadata, indent=4),
        encoding="utf-8"
    )


def sync_document(file_path, metadata):
    """Synchronize document and store freshness metadata."""

    content = file_path.read_text(encoding="utf-8")

    now = datetime.now(timezone.utc)

    metadata[file_path.name] = {
        "source": str(file_path),
        "last_synced_at": now.isoformat(),
        "allowed_roles": DOCUMENT_ROLES[file_path.name],
        "content": content
    }

    print(f"Synchronized: {file_path.name}")

    return metadata


def refresh_stale_documents():
    """Refresh missing, modified, or older-than-24-hour documents."""

    metadata = load_metadata()
    now = datetime.now(timezone.utc)

    for file_name in DOCUMENT_ROLES:

        file_path = DATA_DIR / file_name

        if not file_path.exists():
            print(f"Missing document: {file_name}")
            continue

        entry = metadata.get(file_name)
        should_sync = entry is None

        if entry:

            last_synced = datetime.fromisoformat(
                entry["last_synced_at"]
            )

            # Check whether document is older than 24 hours
            if now - last_synced > timedelta(hours=FRESHNESS_HOURS):
                print(f"Outdated document: {file_name}")
                should_sync = True

            # Check whether original document has changed
            current_content = file_path.read_text(encoding="utf-8")

            if entry.get("content") != current_content:
                print(f"Changed document: {file_name}")
                should_sync = True

        if should_sync:
            metadata = sync_document(file_path, metadata)

    save_metadata(metadata)


def search_documents(question, user_role):
    """Retrieve relevant documents after checking user permissions."""

    metadata = load_metadata()

    role = user_role.lower().strip()

    if role not in ["employee", "hr"]:
        return "I don't know."

    # Remove common words that do not help identify a document
    stop_words = {
        "what", "is", "the", "a", "an", "about",
        "tell", "me", "please", "policy"
    }

    question_words = {
        word.lower()
        for word in re.findall(r"\b[a-zA-Z0-9]+\b", question)
    } - stop_words

    matching_documents = []

    for file_name, document in metadata.items():

        # Access control is checked BEFORE document retrieval
        if role not in document["allowed_roles"]:
            continue

        content = document["content"]

        content_words = {
            word.lower()
            for word in re.findall(r"\b[a-zA-Z0-9]+\b", content)
        }

        if question_words.intersection(content_words):
            matching_documents.append(content)

    if not matching_documents:
        return "I don't know."

    return "\n\n".join(matching_documents)


def scheduled_refresh():
    """Run freshness checks every hour."""

    while True:
        time.sleep(3600)

        print("\nRunning scheduled freshness check...")

        try:
            refresh_stale_documents()
        except Exception as error:
            print(f"Scheduled refresh failed: {error}")


if __name__ == "__main__":

    print("=" * 60)
    print("TASK 4 - FRESHNESS AND ACCESS CONTROL")
    print("=" * 60)

    # Initial document synchronization
    refresh_stale_documents()

    print("\n1. Employee asking about working hours:")
    print(search_documents("working hours", "employee"))

    print("\n2. Employee asking about salary policy:")
    print(search_documents("salary policy", "employee"))

    print("\n3. HR asking about salary policy:")
    print(search_documents("salary policy", "hr"))

    # Start hourly background freshness scheduler
    scheduler = threading.Thread(
        target=scheduled_refresh,
        daemon=True
    )

    scheduler.start()

    print("\nHourly freshness scheduler started.")
