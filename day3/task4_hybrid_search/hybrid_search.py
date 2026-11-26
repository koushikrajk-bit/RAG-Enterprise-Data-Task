
import csv
import json
import sys
from pathlib import Path

# Make the project root available for importing Task 3
BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

from task3_bm25_vector_baselines.baseline_search import (
    bm25_search,
    vector_search
)

TASK3_DIR = BASE_DIR / "task3_bm25_vector_baselines"
TASK4_DIR = BASE_DIR / "task4_hybrid_search"

QUESTIONS_FILE = TASK3_DIR / "test_questions.json"
RESULT_FILE = TASK4_DIR / "hybrid_results.csv"
ANALYSIS_FILE = TASK4_DIR / "hybrid_analysis.txt"

RRF_K = 60
CANDIDATE_K = 20


def hybrid_search(query, k=3, bm25_weight=0.5):
    """
    Combine BM25 and vector search using weighted
    Reciprocal Rank Fusion.
    """

    if not 0 <= bm25_weight <= 1:
        raise ValueError("bm25_weight must be between 0 and 1.")

    vector_weight = 1 - bm25_weight

    bm25_results = bm25_search(query, k=CANDIDATE_K)
    vector_results = vector_search(query, k=CANDIDATE_K)

    combined = {}

    def add_results(results, weight):
        for rank, result in enumerate(results, start=1):
            content = result["content"]
            metadata = result["metadata"]

            key = (
                metadata.get("source", ""),
                metadata.get("page", ""),
                content
            )

            if key not in combined:
                combined[key] = {
                    "content": content,
                    "metadata": metadata,
                    "score": 0.0
                }

            combined[key]["score"] += weight / (RRF_K + rank)

    add_results(bm25_results, bm25_weight)
    add_results(vector_results, vector_weight)

    ranked_results = sorted(
        combined.values(),
        key=lambda item: item["score"],
        reverse=True
    )

    return ranked_results[:k]


def check_hit(results, expected_source):
    return any(
        result["metadata"].get("source") == expected_source
        for result in results
    )


def run_hybrid_tests():
    with open(QUESTIONS_FILE, "r", encoding="utf-8") as file:
        questions = json.load(file)

    weights = [0.25, 0.50, 0.75]
    weight_scores = {}

    print("=" * 65)
    print("TASK 4 - HYBRID SEARCH WITH RANK FUSION")
    print("=" * 65)

    # Test each BM25 weight
    for weight in weights:
        hits = 0

        for item in questions:
            results = hybrid_search(
                item["question"],
                k=3,
                bm25_weight=weight
            )

            if check_hit(results, item["expected_source"]):
                hits += 1

        weight_scores[weight] = hits

        print(
            f"BM25 weight {weight:.2f} | "
            f"Vector weight {1 - weight:.2f} | "
            f"Hybrid hits: {hits}/{len(questions)}"
        )

    # Select the best weight; prefer 0.50 when tied
    best_weight = max(
        weights,
        key=lambda weight: (
            weight_scores[weight],
            weight == 0.50
        )
    )

    print("\nBest BM25 weight:", best_weight)
    print("Best Vector weight:", 1 - best_weight)

    # Compare BM25, Vector and Hybrid using the selected weight
    rows = []
    bm25_hits = 0
    vector_hits = 0
    hybrid_hits = 0

    print("\n" + "-" * 65)
    print("FINAL TOP-3 COMPARISON")
    print("-" * 65)

    for item in questions:
        query = item["question"]
        expected_source = item["expected_source"]

        bm25_results = bm25_search(query, k=3)
        vector_results = vector_search(query, k=3)
        hybrid_results = hybrid_search(
            query,
            k=3,
            bm25_weight=best_weight
        )

        bm25_hit = check_hit(bm25_results, expected_source)
        vector_hit = check_hit(vector_results, expected_source)
        hybrid_hit = check_hit(hybrid_results, expected_source)

        bm25_hits += bm25_hit
        vector_hits += vector_hit
        hybrid_hits += hybrid_hit

        rows.append({
            "Question": query,
            "BM25 hit (Y/N)": "Y" if bm25_hit else "N",
            "Vector hit (Y/N)": "Y" if vector_hit else "N",
            "Hybrid hit (Y/N)": "Y" if hybrid_hit else "N"
        })

        print(
            f"{'Y' if bm25_hit else 'N'} | "
            f"{'Y' if vector_hit else 'N'} | "
            f"{'Y' if hybrid_hit else 'N'} | {query}"
        )

    total = len(questions)

    print("\n" + "=" * 65)
    print("TOP-3 HIT RATE COMPARISON")
    print("=" * 65)
    print(f"BM25:   {bm25_hits}/{total}")
    print(f"Vector: {vector_hits}/{total}")
    print(f"Hybrid: {hybrid_hits}/{total}")

    # Save submission results
    with open(RESULT_FILE, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(
            file,
            fieldnames=[
                "Question",
                "BM25 hit (Y/N)",
                "Vector hit (Y/N)",
                "Hybrid hit (Y/N)"
            ]
        )
        writer.writeheader()
        writer.writerows(rows)

    # Save weight analysis
    analysis = [
        "HYBRID SEARCH - WEIGHT ANALYSIS",
        "",
        "BM25 weight | Vector weight | Hybrid hits"
    ]

    for weight in weights:
        analysis.append(
            f"{weight:.2f} | {1 - weight:.2f} | "
            f"{weight_scores[weight]}/{total}"
        )

    analysis.extend([
        "",
        f"Selected BM25 weight: {best_weight:.2f}",
        f"Selected Vector weight: {1 - best_weight:.2f}",
        "",
        "Justification:",
        "The selected weight produced the highest top-3 hit count "
        "among the tested weight combinations.",
        "Weighted Reciprocal Rank Fusion combines keyword-based "
        "BM25 ranking with semantic vector ranking.",
        "This helps retrieve documents using both exact terms "
        "and meaning-based matches."
    ])

    ANALYSIS_FILE.write_text(
        "\n".join(analysis),
        encoding="utf-8"
    )

    print("\nSaved:", RESULT_FILE)
    print("Saved:", ANALYSIS_FILE)


if __name__ == "__main__":
    run_hybrid_tests()
