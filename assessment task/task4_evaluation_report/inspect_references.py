
import json
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR / "task2_hybrid_search_reranking"))

from hybrid_search import search

DATASET = Path(__file__).resolve().parent / "golden_15.jsonl"

with open(DATASET, encoding="utf-8") as file:
    questions = [
        json.loads(line)
        for line in file
        if line.strip()
    ]

print("\nREFERENCE CONTEXTS FOR ANSWERABLE QUESTIONS")

for item in questions:
    if not item["answerable"]:
        continue

    print("\n" + "=" * 65)
    print("QUESTION:", item["question"])

    results = search(item["question"], method="hybrid", top_k=1)

    for result in results:
        print("SOURCE:", result["source"])
        print("CONTEXT:", result["text"][:500])
