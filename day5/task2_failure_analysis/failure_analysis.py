
import csv
import json
from pathlib import Path
from collections import Counter, defaultdict

# ==================================================
# PATHS
# ==================================================

BASE_DIR = Path(__file__).resolve().parent
DAY5_DIR = BASE_DIR.parent
PROJECT_ROOT = DAY5_DIR.parent

RESULTS_FILE = (
    DAY5_DIR / "task1_configuration_comparison"
    / "configuration_results.csv"
)

GOLDEN_FILE = (
    PROJECT_ROOT / "day4"
    / "task3_golden_dataset"
    / "golden_30.jsonl"
)

INDEX_FILE = (
    PROJECT_ROOT / "day3"
    / "task1_multi_source_ingestion"
    / "output"
    / "indexed_chunks.json"
)

CSV_OUTPUT = BASE_DIR / "failure_analysis.csv"
MD_OUTPUT = BASE_DIR / "failure_analysis.md"


# ==================================================
# LOAD INPUT FILES
# ==================================================

with open(RESULTS_FILE, encoding="utf-8-sig", newline="") as f:
    results = list(csv.DictReader(f))

with open(GOLDEN_FILE, encoding="utf-8") as f:
    golden = [
        json.loads(line)
        for line in f
        if line.strip()
    ]

with open(INDEX_FILE, encoding="utf-8") as f:
    chunks = json.load(f)


# ==================================================
# INDEX SOURCE DISTRIBUTION
# ==================================================

source_counts = Counter(
    chunk.get("metadata", {}).get("source", "Unknown")
    for chunk in chunks
)

# Normalize filenames:
# employees.csv -> employees
# leaves.csv -> leaves

available_sources = {
    Path(source).stem.lower(): source
    for source in source_counts
}


# ==================================================
# GOLDEN DATASET LOOKUP
# ==================================================

golden_map = {
    item["question"]: item
    for item in golden
}


# ==================================================
# GROUP FAILED QUESTIONS
# ==================================================

failures = defaultdict(list)

for row in results:
    if row.get("source_hit", "").strip().lower() == "false":
        question = row.get("question", "").strip()
        failures[question].append(row)

# Prioritize questions that failed in the most configurations.
ranked_failures = sorted(
    failures.items(),
    key=lambda item: (-len(item[1]), item[0])
)

# Select eight distinct questions.
selected_failures = ranked_failures[:8]


# ==================================================
# FAILURE DIAGNOSIS
# ==================================================

analysis = []

for question, failed_rows in selected_failures:

    expected_source = failed_rows[0].get(
        "expected_source", "Unknown"
    )

    if question in golden_map:
        expected_source = golden_map[question].get(
            "source", expected_source
        )

    normalized_source = Path(expected_source).stem.lower()

    actual_source = available_sources.get(normalized_source)

    matching_source_chunks = [
        chunk for chunk in chunks
        if Path(
            chunk.get("metadata", {}).get("source", "")
        ).stem.lower() == normalized_source
    ]

    question_lower = question.lower()

    # ----------------------------------------------
    # CASE 1: EXPECTED SOURCE NOT INDEXED
    # ----------------------------------------------

    if not matching_source_chunks:

        diagnosis = "Missing source data"

        evidence = (
            f"Expected source '{expected_source}' was not found "
            "in the indexed documents."
        )

        recommendation = (
            "Add the missing source file, ingest its records, "
            "rebuild the index, and rerun the evaluation."
        )

    # ----------------------------------------------
    # CASE 2: PAYSLIP / PAYROLL QUESTIONS
    # ----------------------------------------------

    elif any(term in question_lower for term in [
        "payslip", "net salary", "bonus"
    ]):

        diagnosis = "Missing payroll source or fields"

        evidence = (
            "The indexed source distribution contains no payslip "
            "source. The indexed content also contains no "
            "net_salary or bonus fields."
        )

        recommendation = (
            "Ingest the payroll dataset with employee identifiers, "
            "net_salary, and bonus fields. Use structured database "
            "lookup for payroll questions."
        )

    # ----------------------------------------------
    # CASE 3: EMPLOYEE / LEAVE QUESTIONS
    # ----------------------------------------------

    elif any(term in question_lower for term in [
        "employee", "annual leave", "department", "salary"
    ]):

        diagnosis = "Structured data retrieval weakness"

        evidence = (
            f"The expected source '{actual_source}' exists with "
            f"{len(matching_source_chunks)} indexed chunks. "
            "The evaluation did not retrieve the expected source "
            "within its evaluated results."
        )

        recommendation = (
            "Use exact employee ID or name filtering against "
            "structured records. Add metadata filtering and "
            "consider a direct SQL or CSV lookup for exact values."
        )

    # ----------------------------------------------
    # CASE 4: OTHER RETRIEVAL FAILURES
    # ----------------------------------------------

    else:

        diagnosis = "Retrieval ranking or query matching"

        evidence = (
            f"The expected source '{actual_source}' is indexed, "
            "but the evaluation did not retrieve it successfully."
        )

        recommendation = (
            "Inspect the top retrieved chunks, improve query "
            "matching, and test metadata filtering."
        )

    failed_configurations = [
        row.get("configuration", "Unknown")
        for row in failed_rows
    ]

    analysis.append({
        "question": question,
        "expected_source": expected_source,
        "failed_configurations": "; ".join(
            failed_configurations
        ),
        "failure_count": len(failed_configurations),
        "diagnosis": diagnosis,
        "evidence": evidence,
        "recommended_fix": recommendation
    })


# ==================================================
# SAVE CSV REPORT
# ==================================================

columns = [
    "question",
    "expected_source",
    "failed_configurations",
    "failure_count",
    "diagnosis",
    "evidence",
    "recommended_fix"
]

with open(
    CSV_OUTPUT,
    "w",
    encoding="utf-8-sig",
    newline=""
) as f:

    writer = csv.DictWriter(
        f,
        fieldnames=columns
    )

    writer.writeheader()
    writer.writerows(analysis)


# ==================================================
# SAVE MARKDOWN REPORT
# ==================================================

with open(MD_OUTPUT, "w", encoding="utf-8") as f:

    f.write("# Day 5 - RAG Failure Analysis\n\n")

    f.write("## Dataset overview\n\n")

    total_failed = sum(
        1 for row in results
        if row.get("source_hit", "").lower() == "false"
    )

    f.write(f"- Total evaluation rows: {len(results)}\n")
    f.write(f"- Failed evaluation rows: {total_failed}\n")
    f.write(f"- Unique failed questions: {len(failures)}\n")
    f.write(f"- Selected failure cases: {len(analysis)}\n\n")

    f.write("## Indexed source distribution\n\n")

    for source, count in sorted(source_counts.items()):
        f.write(f"- {source}: {count} chunks\n")

    f.write("\n## Eight worst failure cases\n\n")

    for number, item in enumerate(analysis, start=1):

        f.write(f"### {number}. {item['question']}\n\n")
        f.write(f"- Expected source: {item['expected_source']}\n")
        f.write(
            f"- Failed configurations: "
            f"{item['failed_configurations']}\n"
        )
        f.write(f"- Failure count: {item['failure_count']}\n")
        f.write(f"- Likely diagnosis: {item['diagnosis']}\n")
        f.write(f"- Evidence: {item['evidence']}\n")
        f.write(
            f"- Recommended fix: {item['recommended_fix']}\n\n"
        )

    f.write("## Overall findings\n\n")

    f.write(
        "The current index contains HR policy PDFs and employee "
        "and leave CSV data. It does not contain a payslip source, "
        "net_salary field, or bonus field. Payroll questions "
        "therefore cannot be answered reliably from the current index.\n\n"
    )

    f.write(
        "Employee and leave data sources are present. Their failed "
        "retrievals indicate a likely structured-data retrieval or "
        "ranking weakness, rather than missing source files.\n\n"
    )

    f.write(
        "Recommended improvements include exact record lookup, "
        "employee ID filtering, metadata filtering, and structured "
        "database integration. These are likely diagnoses; inspect "
        "actual retrieved chunks to confirm individual root causes.\n"
    )


# ==================================================
# PRINT SUMMARY
# ==================================================

print("=" * 65)
print("TASK 2 - FAILURE ANALYSIS")
print("=" * 65)

print("Total evaluation rows:", len(results))
print("Failed evaluation rows:", total_failed)
print("Unique failed questions:", len(failures))
print("Selected failure cases:", len(analysis))

print("\nINDEXED SOURCES:")

for source, count in sorted(source_counts.items()):
    print(f"{source}: {count} chunks")

print("\nEIGHT FAILURE CASES:")

for number, item in enumerate(analysis, start=1):

    print(f"\n{number}. {item['question']}")
    print("   Expected source:", item["expected_source"])
    print("   Failed configurations:", item["failed_configurations"])
    print("   Diagnosis:", item["diagnosis"])

print("\n" + "=" * 65)
print("REPORT FILES CREATED")
print("=" * 65)

print(CSV_OUTPUT)
print(MD_OUTPUT)

print("\nTask 2 analysis completed.")
