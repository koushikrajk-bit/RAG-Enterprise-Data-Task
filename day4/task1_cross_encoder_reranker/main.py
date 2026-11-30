
import csv
import json
import sys
import time
from pathlib import Path

from sentence_transformers import CrossEncoder

# Project paths
DAY4_DIR = Path(__file__).resolve().parent
DAY3_DIR = DAY4_DIR.parent.parent / "day3"

sys.path.insert(0, str(DAY3_DIR))

from task4_hybrid_search.hybrid_search import hybrid_search

QUESTIONS_FILE = (
    DAY3_DIR
    / "task3_bm25_vector_baselines"
    / "test_questions.json"
)

RESULT_FILE = DAY4_DIR / "reranking_results.csv"
ANALYSIS_FILE = DAY4_DIR / "reranking_analysis.txt"

MODEL_NAME = "cross-encoder/ms-marco-MiniLM-L-6-v2"

TOP_K = 20
FINAL_K = 5


def load_reranker():
    print("\nLoading Cross-Encoder model...")
    model = CrossEncoder(MODEL_NAME)
    print("Cross-Encoder loaded successfully.")
    return model


def get_correct_rank(results, expected_source):
    """
    Find the first result matching the expected source.
    This measures source-level relevance, not exact chunk identity.
    """
    for rank, result in enumerate(results, start=1):
        if result["metadata"].get("source") == expected_source:
            return rank

    return None


def rerank_results(model, query, candidates):
    """
    Score query-document pairs using the Cross-Encoder.
    Return candidates sorted by descending relevance score.
    """

    pairs = [
        (query, candidate["content"])
        for candidate in candidates
    ]

    start = time.perf_counter()

    scores = model.predict(
        pairs,
        show_progress_bar=False
    )

    latency_ms = (time.perf_counter() - start) * 1000

    reranked = []

    for candidate, score in zip(candidates, scores):
        item = candidate.copy()
        item["reranker_score"] = float(score)
        reranked.append(item)

    reranked.sort(
        key=lambda item: item["reranker_score"],
        reverse=True
    )

    return reranked, latency_ms


def run_evaluation():

    with open(QUESTIONS_FILE, encoding="utf-8") as file:
        questions = json.load(file)

    if len(questions) != 10:
        raise ValueError(
            f"Expected 10 questions, found {len(questions)}"
        )

    model = load_reranker()

    rows = []

    before_ranks = []
    after_ranks = []
    latencies = []

    print("\n" + "=" * 75)
    print("TASK 1 - CROSS-ENCODER RERANKER EVALUATION")
    print("=" * 75)

    for item in questions:

        question = item["question"]
        expected_source = item["expected_source"]

        # Step 1: Hybrid retrieval of top 20
        candidates = hybrid_search(
            question,
            k=TOP_K,
            bm25_weight=0.50
        )

        # Step 2: Find correct source position before reranking
        before_rank = get_correct_rank(
            candidates,
            expected_source
        )

        # Step 3: Cross-Encoder reranking
        reranked, latency_ms = rerank_results(
            model,
            question,
            candidates
        )

        # Step 4: Find correct source position after reranking
        after_rank = get_correct_rank(
            reranked,
            expected_source
        )

        # Step 5: Keep top 5
        final_results = reranked[:FINAL_K]

        if before_rank is not None:
            before_ranks.append(before_rank)

        if after_rank is not None:
            after_ranks.append(after_rank)

        latencies.append(latency_ms)

        rows.append({
            "Question": question,
            "Expected Source": expected_source,
            "Candidates Retrieved": len(candidates),
            "Correct Rank Before": (
                before_rank if before_rank is not None else "Not Found"
            ),
            "Correct Rank After": (
                after_rank if after_rank is not None else "Not Found"
            ),
            "Cross Encoder Latency (ms)": round(latency_ms, 2),
            "Correct Source in Top 5": (
                "Y" if get_correct_rank(
                    final_results, expected_source
                ) is not None else "N"
            )
        })

        print("\nQuestion:", question)
        print("Expected source:", expected_source)
        print("Candidates retrieved:", len(candidates))
        print("Correct rank before:", before_rank or "Not Found")
        print("Correct rank after:", after_rank or "Not Found")
        print(f"Cross-Encoder latency: {latency_ms:.2f} ms")
        print("Final top 5:")
        
        for rank, result in enumerate(final_results, start=1):
            print(
                f"  {rank}. "
                f"{result['metadata'].get('source')} | "
                f"{result['metadata'].get('page')} | "
                f"Score: {result['reranker_score']:.4f}"
            )

    # Save detailed results
    with open(
        RESULT_FILE,
        "w",
        newline="",
        encoding="utf-8-sig"
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=list(rows[0].keys())
        )

        writer.writeheader()
        writer.writerows(rows)

    # Calculate averages
    avg_before = (
        sum(before_ranks) / len(before_ranks)
        if before_ranks else 0
    )

    avg_after = (
        sum(after_ranks) / len(after_ranks)
        if after_ranks else 0
    )

    avg_latency = (
        sum(latencies) / len(latencies)
        if latencies else 0
    )

    top5_hits = sum(
        row["Correct Source in Top 5"] == "Y"
        for row in rows
    )

    # Save analysis
    analysis = [
        "CROSS-ENCODER RERANKER - EVALUATION REPORT",
        "",
        f"Total questions: {len(questions)}",
        f"Hybrid retrieval depth: {TOP_K}",
        f"Final retained chunks: {FINAL_K}",
        f"Cross-Encoder model: {MODEL_NAME}",
        "",
        "AVERAGE CORRECT SOURCE RANK",
        f"Before reranking: {avg_before:.2f}",
        f"After reranking: {avg_after:.2f}",
        "",
        f"Questions with source found before reranking: {len(before_ranks)}/10",
        f"Questions with source found after reranking: {len(after_ranks)}/10",
        f"Correct source in final top 5: {top5_hits}/10",
        f"Average Cross-Encoder latency: {avg_latency:.2f} ms/question",
        "",
        "RANKING EVALUATION NOTE",
        "Correct rank is the first chunk matching the expected source.",
        "This is a source-level relevance proxy, not exact chunk-level ground truth.",
        "Average ranks use questions where the expected source was found.",
        "",
        "BI-ENCODER VS CROSS-ENCODER",
        "1. A bi-encoder independently converts queries and documents into embeddings.",
        "2. A cross-encoder jointly processes a query and document to produce a relevance score.",
        "3. Bi-encoders are efficient for retrieval; cross-encoders improve ranking quality but add latency.",
    ]

    ANALYSIS_FILE.write_text(
        "\n".join(analysis),
        encoding="utf-8"
    )

    print("\n" + "=" * 75)
    print("FINAL EVALUATION SUMMARY")
    print("=" * 75)

    print(f"Average rank before reranking: {avg_before:.2f}")
    print(f"Average rank after reranking:  {avg_after:.2f}")
    print(f"Average extra latency:         {avg_latency:.2f} ms/question")
    print(f"Correct source in final top 5: {top5_hits}/10")

    print("\nSaved:", RESULT_FILE)
    print("Saved:", ANALYSIS_FILE)


if __name__ == "__main__":
    run_evaluation()
