
import json
import csv
import sqlite3
import sys
import argparse
import re
import asyncio
import instructor

from pathlib import Path
from openai import OpenAI
from litellm import AsyncOpenAI

from ragas.llms import llm_factory
from ragas.embeddings.base import embedding_factory
from ragas.metrics.collections import (
    Faithfulness,
    AnswerRelevancy,
    ContextPrecision,
    ContextRecall,
)


# ============================================================
# PATHS
# ============================================================

DAY4_DIR = Path(__file__).resolve().parent.parent
DAY3_DIR = DAY4_DIR.parent / "day3"

GOLDEN_FILE = DAY4_DIR / "task3_golden_dataset" / "golden_30.jsonl"
DB_FILE = DAY3_DIR / "task2_mock_sql" / "mock_postgres.db"
RESULT_FILE = Path(__file__).resolve().parent / "ragas_results.csv"

HYBRID_SEARCH_DIR = DAY3_DIR / "task4_hybrid_search"
sys.path.insert(0, str(HYBRID_SEARCH_DIR))

from hybrid_search import hybrid_search


# ============================================================
# OLLAMA CONFIGURATION
# ============================================================

OLLAMA_URL = "http://localhost:11434/v1"

# Model used for RAG answer generation
ANSWER_MODEL = "llama3.2:3b"

# Stronger model used for RAGAS evaluation
RAGAS_MODEL = "qwen2.5:1.5b"

# Embedding model
EMBEDDING_MODEL = "nomic-embed-text:latest"


# ============================================================
# OLLAMA CLIENTS
# ============================================================

# Synchronous client for answer generation
answer_client = OpenAI(
    api_key="ollama",
    base_url=OLLAMA_URL,
)

# Asynchronous client for RAGAS
ragas_client = AsyncOpenAI(
    api_key="ollama",
    base_url=OLLAMA_URL,
)

# RAGAS LLM using Instructor JSON mode
ragas_llm = llm_factory(
    RAGAS_MODEL,
    provider="openai",
    client=ragas_client,
    adapter="instructor",
    mode=instructor.Mode.JSON,
)

# Asynchronous embeddings client
ragas_embeddings = embedding_factory(
    provider="openai",
    model=EMBEDDING_MODEL,
    client=ragas_client,
)


# ============================================================
# RAGAS METRICS
# ============================================================

metrics = {
    "faithfulness": Faithfulness(
        llm=ragas_llm
    ),

    "answer_relevancy": AnswerRelevancy(
        llm=ragas_llm,
        embeddings=ragas_embeddings,
    ),

    "context_precision": ContextPrecision(
        llm=ragas_llm
    ),

    "context_recall": ContextRecall(
        llm=ragas_llm
    ),
}


# ============================================================
# LOAD GOLDEN DATASET
# ============================================================

def load_dataset():

    records = []

    if not GOLDEN_FILE.exists():
        raise FileNotFoundError(
            f"Golden dataset not found: {GOLDEN_FILE}"
        )

    with open(
        GOLDEN_FILE,
        "r",
        encoding="utf-8"
    ) as file:

        for line in file:

            if line.strip():
                records.append(json.loads(line))

    return records


# ============================================================
# SQL RETRIEVAL
# ============================================================

def sql_retrieval(question, source):

    source = source.lower().replace(".csv", "")

    if not DB_FILE.exists():
        raise FileNotFoundError(
            f"Database not found: {DB_FILE}"
        )

    names = ["John", "Sarah", "David", "Emma", "Alex"]

    conn = sqlite3.connect(DB_FILE)

    try:

        cursor = conn.cursor()

        employee_name = next(
            (
                name for name in names
                if name.lower() in question.lower()
            ),
            None,
        )

        id_match = re.search(
            r"\b(?:employee\s*)?(?:ID\s*)?(\d{3})\b",
            question,
            re.IGNORECASE,
        )

        emp_id = (
            int(id_match.group(1))
            if id_match
            else None
        )

        if employee_name:

            cursor.execute(
                """
                SELECT emp_id
                FROM employees
                WHERE LOWER(name) = LOWER(?)
                """,
                (employee_name,),
            )

            row = cursor.fetchone()

            if row:
                emp_id = row[0]

        context = ""

        # ----------------------------------------------------
        # PAYSLIPS
        # ----------------------------------------------------

        if source == "payslips":

            months = {
                "jan": "01",
                "january": "01",
                "feb": "02",
                "february": "02",
                "mar": "03",
                "march": "03",
                "apr": "04",
                "april": "04",
                "may": "05",
                "jun": "06",
                "june": "06",
                "jul": "07",
                "july": "07",
                "aug": "08",
                "august": "08",
                "sep": "09",
                "sept": "09",
                "september": "09",
                "oct": "10",
                "october": "10",
                "nov": "11",
                "november": "11",
                "dec": "12",
                "december": "12",
            }

            month_match = re.search(
                r"\b(january|february|march|april|may|june|"
                r"july|august|september|october|november|december|"
                r"jan|feb|mar|apr|jun|jul|aug|sep|sept|oct|nov|dec)"
                r"\s+(\d{4})\b",
                question,
                re.IGNORECASE,
            )

            month = None

            if month_match:

                month_name = month_match.group(1).lower()
                year = month_match.group(2)

                month = year + "-" + months[month_name]

            if emp_id and month:

                cursor.execute(
                    """
                    SELECT
                        e.name,
                        p.emp_id,
                        p.month,
                        p.basic_salary,
                        p.deductions,
                        p.net_salary
                    FROM payslips p
                    JOIN employees e
                        ON p.emp_id = e.emp_id
                    WHERE p.emp_id = ?
                      AND p.month = ?
                    """,
                    (emp_id, month),
                )

                row = cursor.fetchone()

                context = (
                    str(row)
                    if row
                    else "No matching payslip found."
                )

            else:

                context = (
                    "Employee name or payslip month "
                    "could not be identified."
                )

        # ----------------------------------------------------
        # EMPLOYEES
        # ----------------------------------------------------

        elif source == "employees":

            if emp_id:

                cursor.execute(
                    """
                    SELECT emp_id, name, department, salary
                    FROM employees
                    WHERE emp_id = ?
                    """,
                    (emp_id,),
                )

            elif employee_name:

                cursor.execute(
                    """
                    SELECT emp_id, name, department, salary
                    FROM employees
                    WHERE LOWER(name) = LOWER(?)
                    """,
                    (employee_name,),
                )

            else:

                cursor.execute(
                    """
                    SELECT emp_id, name, department, salary
                    FROM employees
                    WHERE 1 = 0
                    """
                )

            row = cursor.fetchone()

            context = (
                str(row)
                if row
                else (
                    "No matching employee information found. "
                    "Bonus information is not stored in this table."
                )
            )

        # ----------------------------------------------------
        # LEAVES
        # ----------------------------------------------------

        elif source == "leaves":

            if emp_id:

                cursor.execute(
                    """
                    SELECT
                        e.name,
                        l.emp_id,
                        l.leave_type,
                        l.total_days,
                        l.used_days,
                        l.remaining_days
                    FROM leaves l
                    JOIN employees e
                        ON l.emp_id = e.emp_id
                    WHERE l.emp_id = ?
                    """,
                    (emp_id,),
                )

                row = cursor.fetchone()

                context = (
                    str(row)
                    if row
                    else "No matching leave record found."
                )

            else:

                context = "No employee ID was identified."

        else:

            context = f"Unsupported SQL source: {source}"

        return [context]

    finally:
        conn.close()


# ============================================================
# DOCUMENT RETRIEVAL
# ============================================================

def retrieve_contexts(question):

    results = hybrid_search(
        question,
        k=5,
    )

    contexts = []

    for result in results:

        metadata = result["metadata"]

        context = (
            "Source: "
            + str(metadata.get("source", "Unknown"))
            + " | Page: "
            + str(metadata.get("page", "Unknown"))
            + "\n"
            + result["content"]
        )

        contexts.append(context)

    if not contexts:
        contexts = ["No relevant document context found."]

    return contexts


# ============================================================
# ANSWER GENERATION
# ============================================================

def generate_answer(question, contexts):

    context_text = "\n\n".join(contexts)

    response = answer_client.chat.completions.create(
        model=ANSWER_MODEL,
        temperature=0,
        messages=[
            {
                "role": "system",
                "content": (
                    "Answer the question using only the supplied "
                    "context. Do not use outside knowledge. "
                    "If the answer is not explicitly supported "
                    "by the context, reply exactly: I don't know"
                ),
            },
            {
                "role": "user",
                "content": (
                    "Context:\n"
                    + context_text
                    + "\n\nQuestion:\n"
                    + question
                ),
            },
        ],
    )

    answer = response.choices[0].message.content

    if not answer:
        return "I don't know"

    return answer.strip()


# ============================================================
# EVALUATE ONE QUESTION
# ============================================================

async def evaluate_question_async(item):

    question = item["question"]
    reference = item["ground_truth"]
    source = item["source"]

    print("\nEvaluating:", question)

    normalized_source = source.lower().replace(".csv", "")

    # SQL retrieval
    if normalized_source in [
        "employees",
        "leaves",
        "payslips",
    ]:

        contexts = sql_retrieval(
            question,
            normalized_source,
        )

    # PDF/document retrieval
    else:

        contexts = retrieve_contexts(question)

    answer = generate_answer(
        question,
        contexts,
    )

    print("Answer:", answer)

    scores = {}

    # --------------------------------------------------------
    # 1. FAITHFULNESS
    # --------------------------------------------------------

    print("Calculating Faithfulness...")

    result = await metrics["faithfulness"].ascore(
        user_input=question,
        response=answer,
        retrieved_contexts=contexts,
    )

    scores["faithfulness"] = result.value

    # --------------------------------------------------------
    # 2. ANSWER RELEVANCY
    # --------------------------------------------------------

    print("Calculating Answer Relevancy...")

    result = await metrics["answer_relevancy"].ascore(
        user_input=question,
        response=answer,
    )

    scores["answer_relevancy"] = result.value

    # --------------------------------------------------------
    # 3. CONTEXT PRECISION
    # --------------------------------------------------------

    print("Calculating Context Precision...")

    result = await metrics["context_precision"].ascore(
        user_input=question,
        reference=reference,
        retrieved_contexts=contexts,
    )

    scores["context_precision"] = result.value

    # --------------------------------------------------------
    # 4. CONTEXT RECALL
    # --------------------------------------------------------

    print("Calculating Context Recall...")

    result = await metrics["context_recall"].ascore(
        user_input=question,
        retrieved_contexts=contexts,
        reference=reference,
    )

    scores["context_recall"] = result.value

    return {
        "question": question,
        "answer": answer,
        "ground_truth": reference,
        "source": source,
        "contexts": json.dumps(contexts),
        **scores,
    }


# ============================================================
# MAIN EVALUATION PIPELINE
# ============================================================

async def main_async():

    parser = argparse.ArgumentParser(
        description="RAGAS evaluation for Enterprise RAG"
    )

    parser.add_argument(
        "--limit",
        type=int,
        default=5,
        help="Number of golden questions to evaluate",
    )

    args = parser.parse_args()

    if args.limit < 1:
        raise ValueError("Limit must be at least 1.")

    dataset = load_dataset()
    selected = dataset[:args.limit]

    print("=" * 65)
    print("TASK 4 - RAGAS EVALUATION")
    print("=" * 65)

    print("Total golden questions:", len(dataset))
    print("Questions selected:", len(selected))
    print("Answer generation model:", ANSWER_MODEL)
    print("RAGAS evaluation model:", RAGAS_MODEL)
    print("Embedding model:", EMBEDDING_MODEL)

    results = []

    for index, item in enumerate(selected, start=1):

        print("\n" + "-" * 65)
        print("Question", index, "of", len(selected))
        print("-" * 65)

        result = await evaluate_question_async(item)

        results.append(result)

        print("\nQuestion scores:")

        for metric_name in metrics:

            print(
                metric_name,
                ":",
                round(result[metric_name], 4),
            )

    if not results:

        print("No evaluation results generated.")
        return

    # --------------------------------------------------------
    # SAVE CSV
    # --------------------------------------------------------

    fieldnames = list(results[0].keys())

    with open(
        RESULT_FILE,
        "w",
        newline="",
        encoding="utf-8-sig",
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=fieldnames,
        )

        writer.writeheader()
        writer.writerows(results)

    # --------------------------------------------------------
    # FINAL SUMMARY
    # --------------------------------------------------------

    print("\n" + "=" * 65)
    print("FINAL RAGAS EVALUATION SUMMARY")
    print("=" * 65)

    for metric_name in metrics:

        average = sum(
            row[metric_name]
            for row in results
        ) / len(results)

        print(
            metric_name,
            "average:",
            round(average, 4),
        )

    print("\nEvaluated questions:", len(results))
    print("Results saved:", RESULT_FILE)


# ============================================================
# ENTRY POINT
# ============================================================

if __name__ == "__main__":

    asyncio.run(main_async())
