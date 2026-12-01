
import csv
import json
import sys
import time
from pathlib import Path

from sentence_transformers import CrossEncoder

# --------------------------------------------------
# PATHS
# --------------------------------------------------

TASK_DIR = Path(__file__).resolve().parent
DAY5_DIR = TASK_DIR.parent
PROJECT_DIR = DAY5_DIR.parent

GOLDEN_FILE = (
    PROJECT_DIR
    / "day4"
    / "task3_golden_dataset"
    / "golden_30.jsonl"
)

OUTPUT_FILE = TASK_DIR / "configuration_results.csv"
SUMMARY_FILE = TASK_DIR / "comparison_summary.txt"

sys.path.insert(0, str(PROJECT_DIR))

# --------------------------------------------------
# IMPORT DAY 3 RETRIEVAL METHODS
# --------------------------------------------------

from day3.task3_bm25_vector_baselines.baseline_search import vector_search
from day3.task4_hybrid_search.hybrid_search import hybrid_search


# --------------------------------------------------
# SETTINGS
# --------------------------------------------------

TOP_K = 5
RERANK_CANDIDATES = 20

MODEL_NAME = "cross-encoder/ms-marco-MiniLM-L-6-v2"


# --------------------------------------------------
# LOAD GOLDEN DATASET
# --------------------------------------------------

def load_golden_dataset():

    if not GOLDEN_FILE.exists():
        raise FileNotFoundError(
            f"Golden dataset not found: {GOLDEN_FILE}"
        )

    questions = []

    with open(GOLDEN_FILE, "r", encoding="utf-8") as file:
        for line in file:
            if line.strip():
                questions.append(json.loads(line))

    print(f"Loaded {len(questions)} golden questions.")

    return questions


# --------------------------------------------------
# GET QUESTION AND EXPECTED SOURCE
# --------------------------------------------------

def get_question(item):

    return (
        item.get("question")
        or item.get("query")
        or item.get("input")
        or ""
    )


def get_expected_source(item):

    return (
        item.get("expected_source")
        or item.get("source")
        or item.get("expected_document")
        or ""
    )


# --------------------------------------------------
# SOURCE MATCHING
# --------------------------------------------------

def source_hit(results, expected_source):

    if not expected_source:
        return None

    expected = Path(str(expected_source)).name.lower()

    for result in results[:TOP_K]:

        metadata = result.get("metadata", {})

        if not isinstance(metadata, dict):
            metadata = {}

        retrieved_source = (
            metadata.get("source")
            or result.get("source")
            or result.get("document")
            or ""
        )

        retrieved_source = Path(
            str(retrieved_source)
        ).name.lower()

        if retrieved_source == expected:
            return True

    return False


# --------------------------------------------------
# LOAD CROSS-ENCODER
# --------------------------------------------------

def load_reranker():

    print("\nLoading Cross-Encoder model...")
    print(f"Model: {MODEL_NAME}")

    model = CrossEncoder(MODEL_NAME)

    print("Cross-Encoder loaded successfully.")

    return model


# --------------------------------------------------
# HYBRID + CROSS-ENCODER SEARCH
# --------------------------------------------------

def rerank_search(query, k=TOP_K):

    # Step 1: Retrieve 20 candidates using hybrid search
    candidates = hybrid_search(
        query,
        k=RERANK_CANDIDATES,
        bm25_weight=0.50
    )

    if not candidates:
        return [], 0.0

    # Step 2: Prepare query-document pairs
    pairs = [
        (query, candidate["content"])
        for candidate in candidates
    ]

    # Step 3: Rerank candidates
    start_time = time.perf_counter()

    scores = reranker.predict(
        pairs,
        show_progress_bar=False
    )

    reranker_latency = (
        time.perf_counter() - start_time
    ) * 1000

    # Step 4: Attach relevance scores
    reranked = []

    for candidate, score in zip(candidates, scores):

        item = candidate.copy()
        item["reranker_score"] = float(score)

        reranked.append(item)

    # Step 5: Sort by relevance score
    reranked.sort(
        key=lambda item: item["reranker_score"],
        reverse=True
    )

    # Step 6: Return final top 5
    return reranked[:k], reranker_latency


# --------------------------------------------------
# EVALUATE CONFIGURATION
# --------------------------------------------------

def evaluate_configuration(name, search_function, questions):

    print(f"\n{'=' * 65}")
    print(f"Evaluating: {name}")
    print("=" * 65)

    total_hits = 0
    total_latency = 0
    total_reranker_latency = 0
    evaluated = 0

    results_data = []

    for index, item in enumerate(questions, start=1):

        question = get_question(item)
        expected_source = get_expected_source(item)

        if not question:
            print(f"Skipping question {index}: empty question.")
            continue

        start_time = time.perf_counter()

        try:

            search_output = search_function(
                question,
                k=TOP_K
            )

            reranker_latency = 0.0

            # Reranking search returns results and extra latency
            if (
                isinstance(search_output, tuple)
                and len(search_output) == 2
            ):
                retrieved_results, reranker_latency = search_output
            else:
                retrieved_results = search_output

            total_time = (
                time.perf_counter() - start_time
            ) * 1000

            hit = source_hit(
                retrieved_results,
                expected_source
            )

            evaluated += 1
            total_latency += total_time
            total_reranker_latency += reranker_latency

            if hit is True:
                total_hits += 1

            results_data.append({
                "configuration": name,
                "question": question,
                "expected_source": expected_source,
                "source_hit": hit,
                "latency_ms": round(total_time, 2),
                "reranker_latency_ms": round(
                    reranker_latency, 2
                )
            })

            print(
                f"{index}/{len(questions)} | "
                f"Hit: {hit} | "
                f"Latency: {total_time:.2f} ms"
            )

        except Exception as error:

            print(
                f"Error evaluating question {index}: {error}"
            )

            results_data.append({
                "configuration": name,
                "question": question,
                "expected_source": expected_source,
                "source_hit": False,
                "latency_ms": 0,
                "reranker_latency_ms": 0
            })

    hit_rate = (
        total_hits / evaluated * 100
        if evaluated else 0
    )

    average_latency = (
        total_latency / evaluated
        if evaluated else 0
    )

    average_reranker_latency = (
        total_reranker_latency / evaluated
        if evaluated else 0
    )

    summary = {
        "configuration": name,
        "total_questions": evaluated,
        "source_hits": total_hits,
        "hit_rate_percent": round(hit_rate, 2),
        "average_latency_ms": round(average_latency, 2),
        "average_reranker_latency_ms": round(
            average_reranker_latency, 2
        )
    }

    print("\nConfiguration summary:")
    print(summary)

    return results_data, summary


# --------------------------------------------------
# SAVE DETAILED RESULTS
# --------------------------------------------------

def save_results(all_results):

    if not all_results:
        print("No results to save.")
        return

    with open(
        OUTPUT_FILE,
        "w",
        newline="",
        encoding="utf-8-sig"
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=[
                "configuration",
                "question",
                "expected_source",
                "source_hit",
                "latency_ms",
                "reranker_latency_ms"
            ]
        )

        writer.writeheader()
        writer.writerows(all_results)

    print(f"\nDetailed results saved: {OUTPUT_FILE}")


# --------------------------------------------------
# SAVE COMPARISON SUMMARY
# --------------------------------------------------

def save_summary(summaries):

    with open(
        SUMMARY_FILE,
        "w",
        encoding="utf-8"
    ) as file:

        file.write("RAG CONFIGURATION COMPARISON\n")
        file.write("=" * 70 + "\n\n")

        for summary in summaries:

            file.write(
                f"Configuration: {summary['configuration']}\n"
            )

            file.write(
                f"Questions evaluated: {summary['total_questions']}\n"
            )

            file.write(
                f"Correct source hits: {summary['source_hits']}\n"
            )

            file.write(
                f"Source hit rate: {summary['hit_rate_percent']}%\n"
            )

            file.write(
                f"Average latency: {summary['average_latency_ms']} ms\n"
            )

            file.write(
                "Average reranker latency: "
                f"{summary['average_reranker_latency_ms']} ms\n"
            )

            file.write("-" * 70 + "\n")

    print(f"Comparison summary saved: {SUMMARY_FILE}")


# --------------------------------------------------
# MAIN
# --------------------------------------------------

def main():

    global reranker

    print("=" * 70)
    print("TASK 1 - RAG CONFIGURATION COMPARISON")
    print("=" * 70)

    questions = load_golden_dataset()

    all_results = []
    summaries = []

    # First configuration: Vector Only
    result_rows, summary = evaluate_configuration(
        "Vector Only",
        vector_search,
        questions
    )

    all_results.extend(result_rows)
    summaries.append(summary)

    # Second configuration: Hybrid Search
    result_rows, summary = evaluate_configuration(
        "Hybrid Search",
        hybrid_search,
        questions
    )

    all_results.extend(result_rows)
    summaries.append(summary)

    # Third configuration: Hybrid + Cross-Encoder
    reranker = load_reranker()

    result_rows, summary = evaluate_configuration(
        "Hybrid + Cross-Encoder",
        rerank_search,
        questions
    )

    all_results.extend(result_rows)
    summaries.append(summary)

    # Save results
    save_results(all_results)
    save_summary(summaries)

    # Final comparison
    print("\n" + "=" * 85)
    print("FINAL COMPARISON")
    print("=" * 85)

    print(
        f"{'Configuration':<28}"
        f"{'Hits':<12}"
        f"{'Hit Rate':<15}"
        f"{'Avg Latency':<18}"
    )

    for summary in summaries:

        hits = (
            f"{summary['source_hits']}/"
            f"{summary['total_questions']}"
        )

        print(
            f"{summary['configuration']:<28}"
            f"{hits:<12}"
            f"{str(summary['hit_rate_percent']) + '%':<15}"
            f"{str(summary['average_latency_ms']) + ' ms':<18}"
        )

    print("\nTask 1 evaluation completed successfully.")


if __name__ == "__main__":
    main()
