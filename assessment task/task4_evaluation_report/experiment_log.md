# Task 4 – RAG Evaluation Experiment Log

## 1. Objective

Evaluate two RAG configurations using 15 golden questions and compare retrieval and answer quality.

The configurations tested were:

1. Vector Only
2. Hybrid Search + Cross-Encoder Reranking

## 2. Evaluation Dataset

- Total questions: 15
- Answerable questions: 12
- Unanswerable questions: 3
- Sources: company policy PDF, IT security policy PDF, employee handbook DOCX, and employee Excel data.

The three unanswerable questions covered salary revision schedules, relocation allowance, and company stock options.

## 3. Evaluation Metrics

The following RAGAS metrics were used:

- Faithfulness
- Answer relevancy
- Context precision
- Context recall

Retrieval performance was also checked using Hit@3.

## 4. Results

| Metric | Vector Only | Hybrid + Cross-Encoder |
|---|---:|---:|
| Faithfulness | 1.0000 | 0.8182 |
| Answer Relevancy | 0.9042 | 0.7769 |
| Context Precision | 0.9326 | 0.9576 |
| Context Recall | 1.0000 | 1.0000 |
| Hit@3 | 100% | 100% |

## 5. Observations

- Both configurations achieved 100% Hit@3 on the 12 answerable questions.
- Vector Only achieved higher faithfulness and answer relevancy.
- Hybrid + Cross-Encoder achieved slightly higher context precision.
- Both configurations achieved full context recall.
- All three unanswerable questions correctly returned "I don't know" in both configurations.

## 6. Failure Observations

For some employee leave-balance questions, the hybrid configuration returned "I don't know" even though the expected source was present within the retrieved results.

This indicates that source-level Hit@3 does not always guarantee that the exact answer evidence is ranked highly enough or used successfully during generation.

## 7. Evaluation Limitations

Some individual RAGAS evaluation jobs encountered output-format parsing errors. The evaluation completed with numeric aggregate scores because exception raising was disabled.

The reported scores should therefore be interpreted with this limitation in mind.

## 8. Conclusion

Both configurations achieved 100% Hit@3 on the answerable dataset. Vector Only performed better on faithfulness and answer relevancy, while Hybrid + Cross-Encoder achieved higher context precision.

Further improvements should focus on retrieving exact employee records and ensuring that the answer-generation stage uses the retrieved evidence correctly.
