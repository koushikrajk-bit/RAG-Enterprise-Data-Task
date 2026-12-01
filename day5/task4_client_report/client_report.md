# Enterprise RAG Retrieval Evaluation
## Client Report

**Project:** Enterprise Data Retrieval-Augmented Generation (RAG)  
**Evaluation date:** 1 December 2026  
**Evaluation scope:** Day 5 – Retrieval Configuration Comparison and Failure Analysis

---

## 1. Executive Summary

This evaluation compared three retrieval configurations for an enterprise RAG system using a 30-question golden dataset.

The configurations tested were:

1. Vector Only
2. Hybrid Search
3. Hybrid Search with Cross-Encoder Reranking

Hybrid Search achieved the best balance of retrieval accuracy and response time. It improved the expected-source hit rate from **66.67% to 76.67%** compared with Vector Only, while maintaining a similar average retrieval latency.

Adding Cross-Encoder Reranking did not improve the measured source hit rate and increased average latency significantly.

Based on these results, **Hybrid Search is the recommended configuration for the next development phase.**

## 2. Evaluation Objective and Methodology

The objective was to identify a retrieval configuration that can find relevant enterprise information accurately while maintaining practical response times.

### Evaluation setup

- Test dataset: 30 golden questions.
- Configurations: 3 retrieval approaches.
- Total evaluation runs: 90.
- Retrieval result limit: Top 5 results.
- Evaluation metric: Expected-source hit rate.
- Performance metric: Average retrieval latency.
- Reranking model: `cross-encoder/ms-marco-MiniLM-L-6-v2`.

A source hit was recorded when the expected source document appeared among the top five retrieved results.

**Important:** Source hit rate measures retrieval success. It does not independently establish that the final generated answer is correct, complete, or faithful to the source.

## 3. Configuration Comparison Results

| Configuration | Source Hits | Hit Rate | Average Latency |
|---|---:|---:|---:|
| Vector Only | 20/30 | 66.67% | 30.30 ms |
| Hybrid Search | 23/30 | 76.67% | 30.68 ms |
| Hybrid + Cross-Encoder | 23/30 | 76.67% | 820.24 ms |

### Key observations

**Vector Only**

- Achieved a 66.67% source hit rate.
- Provided the lowest retrieval latency.
- Missed some questions where keyword matching could help.

**Hybrid Search**

- Achieved the highest measured source hit rate of 76.67%, tied with the reranked configuration.
- Improved source retrieval by 10 percentage points compared with Vector Only.
- Maintained an average latency close to Vector Only.

**Hybrid Search with Cross-Encoder**

- Achieved the same 76.67% source hit rate as Hybrid Search.
- Had an average latency of 820.24 ms.
- Did not provide a measurable improvement in the selected top-five source hit metric during this experiment.

## 4. Failure Analysis

The evaluation contained 90 result rows, with 24 failed retrieval rows across the three configurations. These failures represented 10 unique questions. Eight representative worst-performing questions were selected for detailed analysis.

The analysis identified two major categories of issues:

### A. Missing source data

Some questions requested payroll information, including net salary and bonus amounts.

The indexed data did not contain a payslips source, and the expected payroll fields were not present in the inspected indexed records.

**Recommended action:** Ingest the approved payroll data source and verify that required fields are available before evaluating these questions again.

### B. Structured data retrieval weaknesses

Some questions requested exact employee details and leave balances from SQL-style data sources.

Although employee and leave records were present in the index, the retrieval system did not consistently retrieve the expected source for these questions.

**Recommended action:** Improve structured-data retrieval using employee ID filters, metadata filtering, and direct database lookups for exact-value questions.

These findings are diagnostic observations from the available indexed data and evaluation results. Further inspection of retrieved chunks and database records should be used to confirm individual root causes.

## 5. Recommendations and Next Steps

Based on the measured results, the following actions are recommended:

1. **Adopt Hybrid Search:** Use it as the baseline retrieval configuration for the next development phase.
2. **Improve structured-data retrieval:** Add exact employee ID matching and metadata filters.
3. **Complete payroll ingestion:** Include the approved payslips source and required salary and bonus fields.
4. **Expand evaluation:** Test additional questions covering employee, leave, HR policy, IT security, and payroll information.
5. **Evaluate answer quality:** Add answer correctness and faithfulness metrics alongside source hit rate.
6. **Reassess reranking:** Investigate whether reranking improves answer quality or ranking relevance enough to justify its additional latency.

## 6. Limitations

- The comparison used a 30-question golden dataset.
- Results reflect the tested documents, questions, retrieval settings, and top-five result limit.
- Source hit rate does not measure final answer correctness.
- The cross-encoder configuration did not improve the measured source hit rate in this experiment; other datasets or ranking metrics may produce different results.
- Missing payroll data limits the system's ability to answer payroll-related questions.

## 7. Conclusion

The evaluation shows that Hybrid Search provides a practical improvement over Vector Only for the tested enterprise dataset. It increased the expected-source hit rate by 10 percentage points while keeping average retrieval latency nearly unchanged.

Cross-Encoder Reranking did not improve the measured hit rate and introduced substantially higher latency in this experiment.

The recommended next step is to proceed with Hybrid Search, address missing payroll data and structured-data retrieval weaknesses, and conduct a broader evaluation that measures both retrieval performance and final answer quality.

**Final recommendation: Use Hybrid Search as the current baseline and continue improving data coverage and structured-data retrieval.**