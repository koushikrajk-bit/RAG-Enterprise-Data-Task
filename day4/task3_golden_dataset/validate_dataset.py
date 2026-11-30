
import json
from pathlib import Path
from collections import Counter

file_path = Path(__file__).parent / "golden_30.jsonl"

with open(file_path, "r", encoding="utf-8") as file:
    records = [
        json.loads(line)
        for line in file
        if line.strip()
    ]

print("=" * 50)
print("GOLDEN DATASET VALIDATION")
print("=" * 50)

print("Total questions:", len(records))

unanswerable = [
    item for item in records
    if item["ground_truth"] == "I don't know"
]

print("Unanswerable questions:", len(unanswerable))

source_counts = Counter(
    item["source"] for item in records
)

print("\nSource distribution:")
for source, count in sorted(source_counts.items()):
    print(f"{source}: {count}")

print("\nField validation:")

required_fields = {
    "question",
    "ground_truth",
    "source",
    "page"
}

valid = all(
    set(item.keys()) == required_fields
    and all(item[field] is not None for field in ["question", "ground_truth", "source"])
    for item in records
)

print("All required fields present:", valid)
print("All questions unique:", len({item["question"] for item in records}) == len(records))

if len(records) == 30 and len(unanswerable) == 5 and valid:
    print("\nRESULT: DATASET VALIDATION PASSED")
else:
    print("\nRESULT: CHECK DATASET")
