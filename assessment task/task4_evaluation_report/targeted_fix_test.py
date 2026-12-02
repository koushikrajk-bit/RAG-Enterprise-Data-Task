
import json
import re
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
CHUNKS_FILE = (
    BASE_DIR
    / "task1_multi_format_ingestion"
    / "output"
    / "chunks.json"
)


def get_leave_balance(employee_id):
    with open(CHUNKS_FILE, "r", encoding="utf-8") as file:
        chunks = json.load(file)

    for chunk in chunks:
        metadata = chunk.get("metadata", {})
        source = metadata.get("source", "")

        if source != "employee_data.xlsx":
            continue

        text = chunk.get("text", "")

        # Match the employee ID as a complete field.
        id_pattern = rf"emp_id:\s*{re.escape(str(employee_id))}(?!\d)"
        if not re.search(id_pattern, text):
            continue

        # Only accept a record containing remaining_days.
        match = re.search(r"remaining_days:\s*(\d+)", text)

        if match:
            remaining_days = int(match.group(1))
            return (
                f"Employee {employee_id} has "
                f"{remaining_days} days remaining."
            )

    return f"No leave record found for employee {employee_id}."


if __name__ == "__main__":
    print("TARGETED LEAVE BALANCE LOOKUP")
    print("-" * 40)

    test_ids = [101, 204]

    for employee_id in test_ids:
        print(get_leave_balance(employee_id))
