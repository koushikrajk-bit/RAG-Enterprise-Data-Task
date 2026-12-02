
import json
from pathlib import Path
from datetime import datetime, timezone

BASE_DIR = Path(__file__).resolve().parent
SYNC_FILE = BASE_DIR / "sync_status.json"


def record_sync():
    now = datetime.now(timezone.utc).isoformat()

    status = {
        "connector": "Employee Excel Connector",
        "source": "task1_multi_format_ingestion/data/employee_data.xlsx",
        "sync_schedule": "Every 24 hours",
        "last_synced_at": now,
        "status": "SUCCESS"
    }

    with open(SYNC_FILE, "w", encoding="utf-8") as file:
        json.dump(status, file, indent=4)

    print("Connector sync recorded successfully.")
    print(json.dumps(status, indent=4))


if __name__ == "__main__":
    record_sync()
