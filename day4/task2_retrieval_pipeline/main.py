
import os
import sys
import time
import yaml
import csv
from pathlib import Path
from dotenv import load_dotenv
from sentence_transformers import CrossEncoder

# --------------------------------------------------
# PATHS AND CONFIGURATION
# --------------------------------------------------

TASK_DIR = Path(__file__).resolve().parent
DAY4_DIR = TASK_DIR.parent
PROJECT_DIR = DAY4_DIR.parent
DAY3_DIR = PROJECT_DIR / "day3"

sys.path.insert(0, str(DAY3_DIR))

from task4_hybrid_search.hybrid_search import hybrid_search

load_dotenv(TASK_DIR / ".env")

with open(TASK_DIR / "config.yaml", "r", encoding="utf-8") as file:
    config = yaml.safe_load(file)

settings = config["retrieval"]

USE_BM25 = settings["use_bm25"]
USE_VECTOR = settings["use_vector"]
USE_RERANKER = settings["use_reranker"]
TOP_K = settings["top_k"]

MODEL_NAME = os.getenv(
    "RERANKER_MODEL",
    "cross-encoder/ms-marco-MiniLM-L-6-v2"
)

# --------------------------------------------------
# LOAD QUESTIONS
# --------------------------------------------------

QUESTIONS_FILE = (
    DAY3_DIR
    / "task3_bm25_vector_baselines"
    / "test_questions.json"
)

import json

with open(QUESTIONS_FILE, "r", encoding="utf-8") as file:
    questions = json.load(file)

# --------------------------------------------------
# LOAD RERANKER
# --------------------------------------------------

reranker = None

if USE_RERANKER:
    print("Loading Cross-Encoder model...")
    reranker = CrossEncoder(MODEL_NAME)

# --------------------------------------------------
# RETRIEVAL
# --------------------------------------------------

def retrieve(query):
    candidates = []

    if USE_BM25 and USE_VECTOR:
        candidates = hybrid_search(
            query,
            k=max(TOP_K, 20),
            bm25_weight=0.5
        )

    elif USE_BM25 or USE_VECTOR:
        # The existing Day 3 hybrid module combines both methods.
        # When only one method is selected, use the available
        # baseline search function directly.
        from task3_bm25_vector_baselines.baseline_search import (
            bm25_search,
            vector_search
        )

        if USE_BM25:
            candidates = bm25_search(query, k=TOP_K)
        else:
            candidates = vector_search(query, k=TOP_K)

    if not candidates:
        return [], 0.0

    latency = 0.0

    if USE_RERANKER and reranker:
        pairs = [
            [query, item["content"]]
            for item in candidates
        ]

        start = time.perf_counter()
        scores = reranker.predict(
            pairs,
            show_progress_bar=False
        )
        latency = time.perf_counter() - start

        for item, score in zip(candidates, scores):
            item["reranker_score"] = float(score)

        candidates.sort(
            key=lambda item: item["reranker_score"],
            reverse=True
        )

    return candidates[:TOP_K], latency

# --------------------------------------------------
# RUN EVALUATION
# --------------------------------------------------

results = []

print("=" * 65)
print("TASK 2 - CONFIGURABLE RETRIEVAL PIPELINE")
print("=" * 65)

print("BM25 enabled:", USE_BM25)
print("Vector enabled:", USE_VECTOR)
print("Reranker enabled:", USE_RERANKER)
print("Top K:", TOP_K)
print("Chunk size setting:", settings["chunk_size"])

for index, question_data in enumerate(questions, start=1):
    query = question_data["question"]
    expected_source = question_data["expected_source"]

    retrieved, latency = retrieve(query)

    correct = any(
        item["metadata"].get("source") == expected_source
        for item in retrieved
    )

    results.append({
        "question": query,
        "expected_source": expected_source,
        "correct_source_found": correct,
        "result_count": len(retrieved),
        "reranker_latency_ms": round(latency * 1000, 2)
    })

    print(f"\nQuestion {index}: {query}")
    print("Expected source:", expected_source)
    print("Correct source found:", correct)

    for rank, item in enumerate(retrieved, start=1):
        metadata = item["metadata"]
        print(
            f"  {rank}. {metadata.get('source')} "
            f"| Page: {metadata.get('page')}"
        )

# --------------------------------------------------
# SAVE RESULTS
# --------------------------------------------------

OUTPUT_FILE = TASK_DIR / "retrieval_results.csv"

with open(
    OUTPUT_FILE,
    "w",
    newline="",
    encoding="utf-8"
) as file:
    writer = csv.DictWriter(
        file,
        fieldnames=results[0].keys()
    )
    writer.writeheader()
    writer.writerows(results)

total = len(results)
correct_count = sum(
    row["correct_source_found"]
    for row in results
)

print("\n" + "=" * 65)
print("RETRIEVAL PIPELINE SUMMARY")
print("=" * 65)
print("Questions evaluated:", total)
print("Correct source found:", f"{correct_count}/{total}")
print(
    "Source hit rate:",
    f"{correct_count / total * 100:.2f}%"
)
print("Results saved:", OUTPUT_FILE)
