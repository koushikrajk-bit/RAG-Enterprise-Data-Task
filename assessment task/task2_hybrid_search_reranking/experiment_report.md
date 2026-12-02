# Task 2 — Hybrid Search and Reranking Experiment Report

## 1. Objective
Implement and compare keyword, vector, hybrid, and cross-encoder reranking retrieval methods using the 155 indexed document chunks.

## 2. Retrieval Methods
- BM25: Keyword-based retrieval.
- TF-IDF Vector: Semantic similarity retrieval.
- Hybrid Search: Reciprocal Rank Fusion (RRF) combining BM25 and vector results.
- Cross-Encoder: Reranks the top 20 hybrid candidates and returns the top 5.

## 3. Evaluation
A test dataset of 10 questions was evaluated using Hit@3.

| Method | Hits | Hit@3 |
|---|---:|---:|
| BM25 | 8/10 | 80% |
| TF-IDF Vector | 10/10 | 100% |
| Hybrid RRF | 10/10 | 100% |
| Hybrid + Cross-Encoder | 10/10 | 100% |

## 4. Findings
BM25 achieved 80% retrieval accuracy. TF-IDF vector search achieved 100%. Combining keyword and vector retrieval through Reciprocal Rank Fusion also achieved 100%.

Cross-encoder reranking maintained 100% Hit@3 while reranking the top 20 hybrid candidates.

## 5. Conclusion
Hybrid retrieval and cross-encoder reranking achieved the best combined retrieval performance in this experiment. Hybrid search is the recommended configuration because it achieved 100% Hit@3 without requiring the additional cross-encoder reranking step.
