
import csv
from pathlib import Path

from hybrid_search import search

BASE_DIR = Path(__file__).resolve().parent

# 10 test questions and expected source documents
questions = [
    {
        "question": "What are the company's working hours?",
        "expected": "company_policy.pdf"
    },
    {
        "question": "How many annual leave days do employees receive?",
        "expected": "company_policy.pdf"
    },
    {
        "question": "Who approves employee leave requests?",
        "expected": "company_policy.pdf"
    },
    {
        "question": "What is the minimum password length?",
        "expected": "it_security_policy.pdf"
    },
    {
        "question": "Is multi-factor authentication mandatory?",
        "expected": "it_security_policy.pdf"
    },
    {
        "question": "How should employees report security incidents?",
        "expected": "it_security_policy.pdf"
    },
    {
        "question": "What benefits do eligible employees receive?",
        "expected": "employee_handbook.docx"
    },
    {
        "question": "What are the workplace safety responsibilities?",
        "expected": "employee_handbook.docx"
    },
    {
        "question": "What is the remaining annual leave balance for employee 101?",
        "expected": "employee_data.xlsx"
    },
    {
        "question": "Find information about HR-204 and its leave balance.",
        "expected": "employee_data.xlsx"
    }
]

methods = ["bm25", "vector", "hybrid", "reranker"]

results = []

for item in questions:
    question = item["question"]
    expected = item["expected"]

    print(f"\nQuestion: {question}")

    for method in methods:
        found = search(question, method, top_k=3)

        sources = [result["source"] for result in found]
        hit = expected in sources

        results.append({
            "question": question,
            "method": method,
            "expected_source": expected,
            "retrieved_sources": ";".join(sources),
            "hit_at_3": hit
        })

        print(
            f"{method.upper()}: "
            f"{'HIT' if hit else 'MISS'}"
        )

# Save detailed results
output_file = BASE_DIR / "evaluation_results.csv"

with open(output_file, "w", newline="", encoding="utf-8") as file:
    writer = csv.DictWriter(
        file,
        fieldnames=[
            "question",
            "method",
            "expected_source",
            "retrieved_sources",
            "hit_at_3"
        ]
    )
    writer.writeheader()
    writer.writerows(results)

print("\nHIT@3 SUMMARY")

for method in methods:
    method_results = [
        result for result in results
        if result["method"] == method
    ]

    hits = sum(result["hit_at_3"] for result in method_results)
    percentage = hits / len(questions) * 100

    print(f"{method.upper()}: {hits}/10 ({percentage:.2f}%)")

print(f"\nResults saved to: {output_file}")
