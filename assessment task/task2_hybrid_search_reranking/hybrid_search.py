
import json
from pathlib import Path

from rank_bm25 import BM25Okapi
from sklearn.feature_extraction.text import TfidfVectorizer
from sentence_transformers import CrossEncoder

BASE_DIR = Path(__file__).resolve().parent.parent
CHUNKS_FILE = (
    BASE_DIR / "task1_multi_format_ingestion"
    / "output" / "chunks.json"
)

# Load Task 1 chunks
with open(CHUNKS_FILE, encoding="utf-8") as f:
    chunks = json.load(f)

documents = [item["text"] for item in chunks]

# BM25 index
tokenized_docs = [doc.lower().split() for doc in documents]
bm25 = BM25Okapi(tokenized_docs)

# TF-IDF semantic index
vectorizer = TfidfVectorizer(stop_words="english")
doc_vectors = vectorizer.fit_transform(documents)

# Cross-encoder reranker
print("Loading cross-encoder model...")
reranker = CrossEncoder("cross-encoder/ms-marco-MiniLM-L-6-v2")


def bm25_search(query, top_k=20):
    scores = bm25.get_scores(query.lower().split())
    ranked = sorted(
        range(len(scores)),
        key=lambda i: scores[i],
        reverse=True
    )
    return ranked[:top_k]


def vector_search(query, top_k=20):
    query_vector = vectorizer.transform([query])
    scores = (doc_vectors @ query_vector.T).toarray().flatten()

    ranked = sorted(
        range(len(scores)),
        key=lambda i: scores[i],
        reverse=True
    )
    return ranked[:top_k]


def hybrid_search(query, top_k=20):
    bm25_results = bm25_search(query, top_k)
    vector_results = vector_search(query, top_k)

    # Reciprocal Rank Fusion
    scores = {}

    for rank, index in enumerate(bm25_results):
        scores[index] = scores.get(index, 0) + 1 / (60 + rank + 1)

    for rank, index in enumerate(vector_results):
        scores[index] = scores.get(index, 0) + 1 / (60 + rank + 1)

    return sorted(
        scores,
        key=scores.get,
        reverse=True
    )[:top_k]


def reranked_search(query, top_k=5):
    candidates = hybrid_search(query, top_k=20)

    pairs = [
        (query, documents[index])
        for index in candidates
    ]

    scores = reranker.predict(pairs)

    ranked = sorted(
        zip(candidates, scores),
        key=lambda item: item[1],
        reverse=True
    )

    return [index for index, score in ranked[:top_k]]


def search(query, method="hybrid", top_k=5):
    if method == "bm25":
        results = bm25_search(query, top_k)
    elif method == "vector":
        results = vector_search(query, top_k)
    elif method == "hybrid":
        results = hybrid_search(query, top_k)
    elif method == "reranker":
        results = reranked_search(query, top_k)
    else:
        raise ValueError("Unknown search method")

    return [
        {
            "text": chunks[index]["text"],
            "source": chunks[index]["metadata"]["source"],
            "chunk_id": chunks[index]["chunk_id"]
        }
        for index in results
    ]


if __name__ == "__main__":
    question = "What is the annual leave policy?"

    for method in ["bm25", "vector", "hybrid", "reranker"]:
        print(f"\n--- {method.upper()} ---")

        for result in search(question, method):
            print("Source:", result["source"])
            print("Text:", result["text"][:200])
