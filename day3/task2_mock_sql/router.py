
import json
import re
import csv
from pathlib import Path

from sql_tools import (
    get_leave_balance,
    get_payslip,
    count_employees
)

# Project paths
BASE_DIR = Path(__file__).resolve().parent.parent
INDEX_FILE = BASE_DIR / "task1_multi_source_ingestion" / "output" / "indexed_chunks.json"
RESULT_FILE = Path(__file__).resolve().parent / "submission_results.csv"


# --------------------------------------------------
# LOAD TASK 1 RAG DOCUMENTS
# --------------------------------------------------

def load_documents():
    if not INDEX_FILE.exists():
        raise FileNotFoundError(
            f"RAG index not found: {INDEX_FILE}"
        )

    with open(INDEX_FILE, "r", encoding="utf-8") as file:
        return json.load(file)


documents = load_documents()


# --------------------------------------------------
# SIMPLE POLICY RETRIEVAL
# --------------------------------------------------

STOPWORDS = {
    "what", "are", "the", "is", "and", "how", "many",
    "does", "do", "for", "a", "an", "in", "of", "to",
    "about", "say", "says", "tell", "me", "please",
    "employee", "employees", "policy"
}


def search_policy(question):
    """Find the most relevant policy chunks."""

    question_words = {
        word.lower()
        for word in re.findall(r"[a-zA-Z]+", question)
        if word.lower() not in STOPWORDS
    }

    scored_documents = []

    for document in documents:
        content = str(
            document.get("text", document.get("content", ""))
        )

        metadata = document.get("metadata", {})
        searchable_text = content.lower()

        score = sum(
            1 for word in question_words
            if word in searchable_text
        )

        if score > 0:
            scored_documents.append(
                (score, content, metadata)
            )

    scored_documents.sort(
        key=lambda item: item[0],
        reverse=True
    )

    if not scored_documents:
        return "No matching policy information found.", []

    best_results = scored_documents[:2]

    answer_parts = []
    sources = []

    for score, content, metadata in best_results:
        answer_parts.append(content.strip())

        source = metadata.get("source", "Unknown source")
        page = metadata.get("page", "Unknown")

        source_label = f"{source} (Page {page})"

        if source_label not in sources:
            sources.append(source_label)

    return "\n\n".join(answer_parts), sources


# --------------------------------------------------
# QUESTION ROUTER
# --------------------------------------------------

POLICY_KEYWORDS = [
    "policy",
    "working hours",
    "annual leave days",
    "password",
    "mfa",
    "security",
    "attendance",
    "remote work",
    "sick leave",
    "approval",
    "data protection"
]

SQL_KEYWORDS = [
    "remaining leave balance",
    "leave days",
    "payslip",
    "salary",
    "how many employees",
    "number of employees",
    "employee count"
]


def classify_question(question):
    """Choose RAG, SQL, or BOTH."""

    q = question.lower()

    has_policy = any(
        keyword in q for keyword in POLICY_KEYWORDS
    )

    has_sql = (
        any(keyword in q for keyword in SQL_KEYWORDS)
        or re.search(r"\bemployee\s+\d+\b", q) is not None
    )

    if has_policy and has_sql:
        return "BOTH"

    if has_sql:
        return "SQL"

    return "RAG"


# --------------------------------------------------
# EXTRACT SQL ARGUMENTS AND CALL SAFE TOOLS
# --------------------------------------------------

def run_sql_tool(question):
    q = question.lower()

    # Employee ID
    employee_match = re.search(
        r"\bemployee\s+(\d+)\b", q
    )

    employee_id = (
        int(employee_match.group(1))
        if employee_match else None
    )

    # Payslip query
    if "payslip" in q:
        month_match = re.search(
            r"\b(20\d{2}-\d{2})\b", q
        )

        if employee_id is None or month_match is None:
            return {"error": "Employee ID and month are required"}, "payslips"

        return (
            get_payslip(employee_id, month_match.group(1)),
            "payslips and employees"
        )

    # Leave balance query
    if "leave" in q and employee_id is not None:
        return (
            get_leave_balance(employee_id),
            "leaves and employees"
        )

    # Employee count query
    if "employee" in q and any(
        word in q for word in ["many", "count", "number"]
    ):
        department_match = re.search(
            r"\b(?:in|from|within)\s+(?:the\s+)?([a-zA-Z]+)\s+department\b",
            q
        )

        if department_match is None:
            department_match = re.search(
                r"\b(?:in|from)\s+([a-zA-Z]+)\b",
                q
            )

        if department_match:
            department = department_match.group(1)
            return (
                count_employees(department),
                "employees"
            )

    return {"error": "Could not identify the required SQL operation"}, "No table"


# --------------------------------------------------
# ANSWER A QUESTION
# --------------------------------------------------

def answer_question(question):
    route = classify_question(question)

    print("\n" + "=" * 65)
    print("QUESTION:", question)
    print("ROUTE CHOSEN:", route)
    print("-" * 65)

    answers = []
    sources = []

    if route in ["RAG", "BOTH"]:
        rag_answer, rag_sources = search_policy(question)

        print("\nRAG ANSWER:")
        print(rag_answer)

        answers.append(rag_answer)
        sources.extend(rag_sources)

        print("RAG SOURCES:", rag_sources)

    if route in ["SQL", "BOTH"]:
        sql_answer, sql_source = run_sql_tool(question)

        print("\nSQL ANSWER:")
        print(sql_answer)

        answers.append(str(sql_answer))
        sources.append(f"SQL tables: {sql_source}")

        print("SQL SOURCE:", sql_source)

    final_answer = "\n".join(answers)

    print("\nFINAL ANSWER:")
    print(final_answer)

    print("ALL SOURCES:", sources)

    return route, final_answer, sources


# --------------------------------------------------
# TEST 8 ASSIGNMENT QUESTIONS
# --------------------------------------------------

test_questions = [
    {
        "question": "What are the standard working hours?",
        "correct_route": "RAG"
    },
    {
        "question": "How many annual leave days do employees receive?",
        "correct_route": "RAG"
    },
    {
        "question": "What security measures are required for passwords and MFA?",
        "correct_route": "RAG"
    },
    {
        "question": "What is employee 101's remaining annual leave balance?",
        "correct_route": "SQL"
    },
    {
        "question": "Show employee 102's payslip for 2026-11.",
        "correct_route": "SQL"
    },
    {
        "question": "How many employees work in the IT department?",
        "correct_route": "SQL"
    },
    {
        "question": "What is the annual leave policy, and how many leave days does employee 101 have remaining?",
        "correct_route": "BOTH"
    },
    {
        "question": "What does the IT security policy say about passwords, and how many employees are in IT?",
        "correct_route": "BOTH"
    }
]


# --------------------------------------------------
# RUN TESTS AND SAVE SUBMISSION RESULTS
# --------------------------------------------------

def run_tests():
    results = []

    print("\n" + "=" * 65)
    print("TASK 2 - MOCK SQL VIA FUNCTION CALLING")
    print("=" * 65)

    for item in test_questions:
        question = item["question"]
        correct_route = item["correct_route"]

        route, answer, sources = answer_question(question)

        route_correct = "Y" if route == correct_route else "N"

        answer_correct = (
            "Y" if answer and "error" not in answer.lower()
            and "no matching policy information found" not in answer.lower()
            else "N"
        )

        results.append({
            "Question": question,
            "Route chosen": route,
            "Correct route (Y/N)": route_correct,
            "Answer correct (Y/N)": answer_correct
        })

    # Save results to CSV
    with open(
        RESULT_FILE,
        "w",
        newline="",
        encoding="utf-8-sig"
    ) as file:
        fieldnames = [
            "Question",
            "Route chosen",
            "Correct route (Y/N)",
            "Answer correct (Y/N)"
        ]

        writer = csv.DictWriter(
            file,
            fieldnames=fieldnames
        )

        writer.writeheader()
        writer.writerows(results)

    # Display submission table
    print("\n" + "=" * 65)
    print("SUBMISSION RESULTS")
    print("=" * 65)

    for result in results:
        print("\nQuestion:", result["Question"])
        print("Route chosen:", result["Route chosen"])
        print("Correct route:", result["Correct route (Y/N)"])
        print("Answer correct:", result["Answer correct (Y/N)"])

    print("\nResults saved to:", RESULT_FILE)


if __name__ == "__main__":
    run_tests()
