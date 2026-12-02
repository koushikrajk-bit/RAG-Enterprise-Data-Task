# RAG Evaluation – Client Report

## Executive Summary

The enterprise RAG search assistant was evaluated using 15 golden questions across company policies, IT security documents, employee handbook content, and employee records.

Two retrieval configurations were compared: Vector Only and Hybrid Search with Cross-Encoder Reranking.

## Evaluation Results

| Metric | Vector Only | Hybrid + Cross-Encoder |
|---|---:|---:|
| Faithfulness | 1.0000 | 0.8182 |
| Answer Relevancy | 0.9042 | 0.7769 |
| Context Precision | 0.9326 | 0.9576 |
| Context Recall | 1.0000 | 1.0000 |
| Hit@3 | 100% | 100% |

## Key Findings

- Both configurations achieved 100% Hit@3 on the 12 answerable questions.
- Vector Only achieved better faithfulness and answer relevancy.
- Hybrid + Cross-Encoder achieved better context precision.
- Both configurations correctly returned "I don't know" for all three unanswerable questions.
- Some hybrid answers failed to use retrieved employee leave records correctly.

## Improvement Implemented

A targeted structured-data lookup was implemented for employee leave-balance questions.

The fix was tested successfully:

- Employee 101: 15 remaining leave days.
- HR-204: 14 remaining leave days.

This improvement retrieves the exact employee record rather than relying only on semantic ranking.

## Recommendation

Based on the evaluation, Vector Only is the stronger baseline for answer faithfulness and relevance in this test dataset.

Hybrid Search with Cross-Encoder can remain an alternative where context precision is important, but its answer-generation behavior should be improved before production deployment.

Further work should focus on reducing unrelated context, improving evidence-grounded generation, and expanding the evaluation dataset.

## Conclusion

The evaluation demonstrates that the RAG assistant can retrieve relevant enterprise information and reject unsupported questions. The targeted employee lookup also demonstrates a practical improvement for structured employee data queries.
