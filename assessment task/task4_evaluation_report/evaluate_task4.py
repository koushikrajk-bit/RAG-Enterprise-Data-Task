
import csv
import json
import sys
from pathlib import Path

from datasets import Dataset
from langchain_ollama import ChatOllama, OllamaEmbeddings
from ragas import evaluate
from ragas.run_config import RunConfig
from ragas.llms import LangchainLLMWrapper
from ragas.embeddings import LangchainEmbeddingsWrapper
from ragas.metrics import (
    faithfulness,
    answer_relevancy,
    context_precision,
    context_recall,
)

BASE_DIR = Path(__file__).resolve().parent
PROJECT_DIR = BASE_DIR.parent

sys.path.insert(
    0, str(PROJECT_DIR / "task2_hybrid_search_reranking")
)

from hybrid_search import search

DATASET_FILE = BASE_DIR / "golden_15.jsonl"

# Reference answers based on the indexed documents
REFERENCES = {
    "What are the company's working hours?":
        "Employees work from 9 AM to 6 PM, Monday to Friday.",

    "How many annual leave days do employees receive?":
        "Employees receive 22 annual leave days per year.",

    "Who approves employee leave requests?":
        "Leave requests require manager approval.",

    "What is the minimum password length?":
        "Passwords must contain at least 12 characters.",

    "Is multi-factor authentication mandatory?":
        "Yes. Multi-factor authentication is mandatory for company systems.",

    "How should employees report security incidents?":
        "Employees must report security incidents immediately to IT.",

    "What benefits do eligible employees receive?":
        "Eligible employees receive health insurance and paid leave.",

    "What are the workplace safety responsibilities?":
        "Employees must follow safety procedures and report hazards.",

    "What is the remaining annual leave balance for employee 101?":
        "Employee 101 has 15 remaining annual leave days.",

    "Find information about HR-204 and its leave balance.":
        "HR-204 belongs to HR and has 14 remaining annual leave days.",

    "What is the remaining annual leave balance for employee 102?":
        "Employee 102 has 18 remaining annual leave days.",

    "What department does employee 101 work in?":
        "Employee 101 works in the IT department.",
}

# Use the smaller local model to reduce laptop load
llm = ChatOllama(
    model="qwen2.5:1.5b",
    temperature=0,
    num_ctx=2048,
    num_predict=256,
    timeout=300,
)

embeddings = OllamaEmbeddings(
    model="nomic-embed-text:latest"
)

ragas_llm = LangchainLLMWrapper(llm)
ragas_embeddings = LangchainEmbeddingsWrapper(embeddings)


def generate_answer(question, contexts):
    context_text = "\n\n".join(contexts)

    prompt = f"""
You are a company information assistant.

Answer using ONLY the supplied document context.
Do not invent information.

If the answer is not present in the context, reply:
I don't know

Question:
{question}

Document context:
{context_text}

Answer:
"""

    response = llm.invoke(prompt)
    return response.content.strip()


# Load golden questions
with open(DATASET_FILE, encoding="utf-8") as file:
    questions = [
        json.loads(line)
        for line in file
        if line.strip()
    ]

configurations = {
    "Vector Only": "vector",
    "Hybrid + Cross-Encoder": "reranker",
}

all_results = []
ragas_summaries = []

for config_name, method in configurations.items():

    print("\n" + "=" * 65)
    print("CONFIGURATION:", config_name)

    ragas_rows = []

    for item in questions:

        question = item["question"]
        answerable = item["answerable"]
        expected_source = item["expected_source"]

        results = search(question, method, top_k=5)

        sources = [r["source"] for r in results]
        contexts = [r["text"] for r in results]

        hit = (
            expected_source in sources[:3]
            if answerable else False
        )

        answer = generate_answer(question, contexts)

        print("\nQuestion:", question)
        print("Answer:", answer)
        print("Hit@3:", hit)

        if not answerable:
            abstained = answer.lower().startswith("i don't know")
            print("Correct abstention:", abstained)

        all_results.append({
            "configuration": config_name,
            "question": question,
            "answer": answer,
            "expected_source": expected_source or "",
            "retrieved_sources": ";".join(sources),
            "hit_at_3": hit,
            "answerable": answerable,
        })

        if answerable:
            ragas_rows.append({
                "question": question,
                "answer": answer,
                "contexts": contexts,
                "ground_truth": REFERENCES[question],
            })

    # Run RAGAS on the 12 answerable questions
    print("\nRunning RAGAS:", config_name)
    print("Using one worker to reduce CPU and memory usage.")

    dataset = Dataset.from_list(ragas_rows)

    scores = evaluate(
        dataset,
        metrics=[
            faithfulness,
            answer_relevancy,
            context_precision,
            context_recall,
        ],
        llm=ragas_llm,
        embeddings=ragas_embeddings,
        run_config=RunConfig(
            timeout=300,
            max_retries=1,
            max_wait=10,
            max_workers=1,
        ),
        raise_exceptions=False,
    )

    score_dict = (
        scores.to_pandas()
        .mean(numeric_only=True)
        .to_dict()
    )

    print("\nRAGAS RESULTS:", config_name)

    for metric, value in score_dict.items():
        print(f"{metric}: {value:.4f}")

    ragas_summaries.append({
        "configuration": config_name,
        **score_dict,
    })


# Save detailed evaluation results
with open(
    BASE_DIR / "evaluation_results.csv",
    "w",
    newline="",
    encoding="utf-8",
) as file:

    writer = csv.DictWriter(
        file,
        fieldnames=all_results[0].keys(),
    )

    writer.writeheader()
    writer.writerows(all_results)


# Save RAGAS comparison
with open(
    BASE_DIR / "ragas_comparison.csv",
    "w",
    newline="",
    encoding="utf-8",
) as file:

    writer = csv.DictWriter(
        file,
        fieldnames=ragas_summaries[0].keys(),
    )

    writer.writeheader()
    writer.writerows(ragas_summaries)


# Final Hit@3 summary
print("\n" + "=" * 65)
print("FINAL HIT@3 SUMMARY")

for config_name in configurations:

    rows = [
        result for result in all_results
        if result["configuration"] == config_name
        and result["answerable"]
    ]

    hits = sum(result["hit_at_3"] for result in rows)

    print(
        f"{config_name}: "
        f"{hits}/{len(rows)} "
        f"({hits / len(rows) * 100:.2f}%)"
    )


print("\nFiles saved:")
print(BASE_DIR / "evaluation_results.csv")
print(BASE_DIR / "ragas_comparison.csv")
