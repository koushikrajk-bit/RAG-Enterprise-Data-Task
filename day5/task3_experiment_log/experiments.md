
# Day 5 - RAG Experiment Log

## 1. Objective

The objective of this experiment is to compare three RAG retrieval configurations and identify the best balance between retrieval accuracy and response latency.

The three configurations tested are:

1. Vector Only
2. Hybrid Search
3. Hybrid Search + Cross-Encoder Reranking

## 2. Experimental Setup

| Parameter | Value |
|---|---|
| Project | Enterprise RAG System |
| Evaluation dataset | Golden dataset |
| Total questions | 30 |
| Total evaluation runs | 90 |
| Retrieval result count | Top 5 |
| Evaluation metric | Expected source hit rate |
| Performance metric | Average retrieval latency |
| Reranking model | cross-encoder/ms-marco-MiniLM-L-6-v2 |

## 3. Experiment Results

| Configuration | Source Hits | Hit Rate | Average Latency |
|---|---:|---:|---:|
| Vector Only | 20/30 | 66.67% | 30.30 ms |
| Hybrid Search | 23/30 | 76.67% | 30.68 ms |
| Hybrid + Cross-Encoder | 23/30 | 76.67% | 820.24 ms |

## 4. Experiment Observations

### Experiment 1: Vector Only

- Achieved a 66.67% source hit rate.
- Provided the fastest baseline retrieval.
- Missed several employee and leave-related structured data questions.

### Experiment 2: Hybrid Search

- Achieved a 76.67% source hit rate.
- Improved retrieval performance by 10 percentage points compared with Vector Only.
- Combined keyword-based and semantic retrieval.
- Added very little latency compared with Vector Only.

### Experiment 3: Hybrid Search + Cross-Encoder

- Achieved a 76.67% source hit rate.
- Did not improve source hit rate over Hybrid Search.
- Increased average latency to 820.24 ms.
- Reranking did not resolve the observed structured-data and missing-source failures.

## 5. Failure Analysis Findings

The failure analysis identified:

- 90 total evaluation rows.
- 24 failed evaluation rows.
- 10 unique failed questions.
- 8 questions selected for detailed analysis.

### Main failure categories

**A. Structured Data Retrieval Weakness**

Employee and leave records exist in the indexed data, but some questions fail retrieval.

Recommended improvement:
- Exact employee ID lookup.
- Metadata filtering.
- Structured database or CSV lookup.

**B. Missing Payroll Data**

The indexed documents do not contain a payslip source.

The indexed content also does not contain the required `net_salary` and `bonus` fields.

Recommended improvement:
- Ingest the payroll dataset.
- Add the required employee and salary fields.
- Use structured database queries for payroll questions.

## 6. Configuration Comparison

| Criteria | Vector Only | Hybrid Search | Hybrid + Cross-Encoder |
|---|---|---|---|
| Retrieval hit rate | 66.67% | 76.67% | 76.67% |
| Average latency | 30.30 ms | 30.68 ms | 820.24 ms |
| Keyword matching | No | Yes | Yes |
| Reranking | No | No | Yes |
| Overall assessment | Baseline | Best balance | High latency |

## 7. Final Configuration Recommendation

**Recommended configuration: Hybrid Search**

Reasons:

1. Achieved the highest measured source hit rate of 76.67%, tied with the reranked configuration.
2. Improved source hit rate by 10 percentage points compared with Vector Only.
3. Maintained a low average latency of 30.68 ms.
4. Avoided the additional latency introduced by Cross-Encoder reranking.
5. Provides a practical balance between retrieval performance and speed.

## 8. Future Improvements

1. Ingest the missing payslip and payroll data.
2. Implement exact employee ID-based retrieval.
3. Introduce metadata filtering for structured records.
4. Evaluate top-10 retrieval in addition to top-5.
5. Measure answer correctness and faithfulness.
6. Re-run the experiments after implementing the improvements.

## 9. Conclusion

The experiment demonstrates that Hybrid Search provides the best balance of retrieval performance and latency among the three tested configurations.

Cross-Encoder reranking did not improve the measured source hit rate and introduced significant additional latency.

Future work should prioritize structured-data retrieval, missing payroll data ingestion, and answer-quality evaluation.
