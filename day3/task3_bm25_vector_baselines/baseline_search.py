
import json
import re
import csv
from pathlib import Path

from rank_bm25 import BM25Okapi
from sentence_transformers import SentenceTransformer, util

BASE_DIR = Path(__file__).resolve().parent.parent
TASK_DIR = Path(__file__).resolve().parent

INDEX_FILE = (
    BASE_DIR / "task1_multi_source_ingestion"
    / "output" / "indexed_chunks.json"
)

TEST_FILE = TASK_DIR / "test_policy.json"
QUESTIONS_FILE = TASK_DIR / "test_questions.json"
RESULT_FILE = TASK_DIR / "baseline_results.csv"


# 1. Load documents
with open(INDEX_FILE, encoding="utf-8") as file:
    documents = json.load(file)

with open(TEST_FILE, encoding="utf-8") as file:
    documents.extend(json.load(file))

texts = [doc["content"] for doc in documents]


# 2. Tokenization
def tokenize(text):
    return re.findall(r"[a-zA-Z0-9-]+", text.lower())


tokenized_documents = [tokenize(text) for text in texts]


# 3. Build BM25 index
print("Building BM25 index...")
bm25_index = BM25Okapi(tokenized_documents)


def bm25_search(query, k=3):
    scores = bm25_index.get_scores(tokenize(query))

    ranked = sorted(
        range(len(scores)),
        key=lambda i: scores[i],
        reverse=True
    )

    return [
        {
            "content": texts[i],
            "metadata": documents[i]["metadata"],
            "score": float(scores[i])
        }
        for i in ranked[:k]
    ]


# 4. Build vector index
print("Loading sentence-transformer model...")
model = SentenceTransformer("all-MiniLM-L6-v2")

print("Generating embeddings...")
embeddings = model.encode(
    texts,
    convert_to_tensor=True,
    show_progress_bar=True
)


def vector_search(query, k=3):
    query_embedding = model.encode(
        query,
        convert_to_tensor=True
    )

    scores = util.cos_sim(query_embedding, embeddings)[0]

    top = scores.topk(k=min(k, len(texts)))

    return [
        {
            "content": texts[int(i)],
            "metadata": documents[int(i)]["metadata"],
            "score": float(score)
        }
        for score, i in zip(top.values, top.indices)
    ]


# 5. Check expected source in top 3
def check_hit(results, expected_source):
    return any(
        result["metadata"].get("source") == expected_source
        for result in results[:3]
    )


# 6. Run all 10 questions
def run_baseline_tests():

    with open(QUESTIONS_FILE, encoding="utf-8") as file:
        questions = json.load(file)

    results = []
    bm25_hits = 0
    vector_hits = 0

    print("\n" + "=" * 65)
    print("TASK 3 - BM25 AND VECTOR SEARCH BASELINE TESTS")
    print("=" * 65)

    for item in questions:
        question = item["question"]
        expected = item["expected_source"]

        bm25_results = bm25_search(question, k=3)
        vector_results = vector_search(question, k=3)

        bm25_hit = check_hit(bm25_results, expected)
        vector_hit = check_hit(vector_results, expected)

        bm25_hits += int(bm25_hit)
        vector_hits += int(vector_hit)

        results.append({
            "Question": question,
            "BM25 hit (Y/N)": "Y" if bm25_hit else "N",
            "Vector hit (Y/N)": "Y" if vector_hit else "N"
        })

        print("\nQuestion:", question)
        print("Expected source:", expected)

        print("BM25 top 3:")
        for rank, result in enumerate(bm25_results, 1):
            print(
                f"  {rank}. "
                f"{result['metadata'].get('source')} "
                f"(score: {result['score']:.4f})"
            )

        print("Vector top 3:")
        for rank, result in enumerate(vector_results, 1):
            print(
                f"  {rank}. "
                f"{result['metadata'].get('source')} "
                f"(score: {result['score']:.4f})"
            )

        print("BM25 hit:", "Y" if bm25_hit else "N")
        print("Vector hit:", "Y" if vector_hit else "N")

    # Save submission table
    with open(
        RESULT_FILE,
        "w",
        newline="",
        encoding="utf-8-sig"
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=[
                "Question",
                "BM25 hit (Y/N)",
                "Vector hit (Y/N)"
            ]
        )

        writer.writeheader()
        writer.writerows(results)

    print("\n" + "=" * 65)
    print("BASELINE HIT RATE @3")
    print("=" * 65)

    print(f"BM25: {bm25_hits}/10")
    print(f"Vector: {vector_hits}/10")

    print("\nSUBMISSION RESULTS")

    for result in results:
        print(
            result["BM25 hit (Y/N)"],
            "|",
            result["Vector hit (Y/N)"],
            "|",
            result["Question"]
        )

    print("\nResults saved to:", RESULT_FILE)


if __name__ == "__main__":
    run_baseline_tests()
