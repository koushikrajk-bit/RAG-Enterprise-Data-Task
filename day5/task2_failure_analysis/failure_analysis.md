# Day 5 - RAG Failure Analysis

## Dataset overview

- Total evaluation rows: 90
- Failed evaluation rows: 24
- Unique failed questions: 10
- Selected failure cases: 8

## Indexed source distribution

- employees.csv: 210 chunks
- hr_policy.pdf: 60 chunks
- it_security_policy.pdf: 60 chunks
- leave_policy.pdf: 60 chunks
- leaves.csv: 210 chunks

## Eight worst failure cases

### 1. How many annual leave days remain for employee 102 in the SQL leaves table?

- Expected source: leaves
- Failed configurations: Vector Only; Hybrid Search; Hybrid + Cross-Encoder
- Failure count: 3
- Likely diagnosis: Structured data retrieval weakness
- Evidence: The expected source 'leaves.csv' exists with 210 indexed chunks. The evaluation did not retrieve the expected source within its evaluated results.
- Recommended fix: Use exact employee ID or name filtering against structured records. Add metadata filtering and consider a direct SQL or CSV lookup for exact values.

### 2. What department does employee 103 belong to according to the SQL employees table?

- Expected source: employees
- Failed configurations: Vector Only; Hybrid Search; Hybrid + Cross-Encoder
- Failure count: 3
- Likely diagnosis: Structured data retrieval weakness
- Evidence: The expected source 'employees.csv' exists with 210 indexed chunks. The evaluation did not retrieve the expected source within its evaluated results.
- Recommended fix: Use exact employee ID or name filtering against structured records. Add metadata filtering and consider a direct SQL or CSV lookup for exact values.

### 3. What is David's net salary for October 2026 according to the payslips table?

- Expected source: payslips
- Failed configurations: Vector Only; Hybrid Search; Hybrid + Cross-Encoder
- Failure count: 3
- Likely diagnosis: Missing source data
- Evidence: Expected source 'payslips' was not found in the indexed documents.
- Recommended fix: Add the missing source file, ingest its records, rebuild the index, and rerun the evaluation.

### 4. What is John's bonus amount in the SQL database?

- Expected source: employees
- Failed configurations: Vector Only; Hybrid Search; Hybrid + Cross-Encoder
- Failure count: 3
- Likely diagnosis: Missing payroll source or fields
- Evidence: The indexed source distribution contains no payslip source. The indexed content also contains no net_salary or bonus fields.
- Recommended fix: Ingest the payroll dataset with employee identifiers, net_salary, and bonus fields. Use structured database lookup for payroll questions.

### 5. What is John's net salary for October 2026 according to the payslips table?

- Expected source: payslips
- Failed configurations: Vector Only; Hybrid Search; Hybrid + Cross-Encoder
- Failure count: 3
- Likely diagnosis: Missing source data
- Evidence: Expected source 'payslips' was not found in the indexed documents.
- Recommended fix: Add the missing source file, ingest its records, rebuild the index, and rerun the evaluation.

### 6. What is Sarah's net salary for October 2026 according to the payslips table?

- Expected source: payslips
- Failed configurations: Vector Only; Hybrid Search; Hybrid + Cross-Encoder
- Failure count: 3
- Likely diagnosis: Missing source data
- Evidence: Expected source 'payslips' was not found in the indexed documents.
- Recommended fix: Add the missing source file, ingest its records, rebuild the index, and rerun the evaluation.

### 7. What is Sarah's salary in the SQL employees table?

- Expected source: employees
- Failed configurations: Vector Only; Hybrid Search; Hybrid + Cross-Encoder
- Failure count: 3
- Likely diagnosis: Structured data retrieval weakness
- Evidence: The expected source 'employees.csv' exists with 210 indexed chunks. The evaluation did not retrieve the expected source within its evaluated results.
- Recommended fix: Use exact employee ID or name filtering against structured records. Add metadata filtering and consider a direct SQL or CSV lookup for exact values.

### 8. How many annual leave days remain for employee 101?

- Expected source: leaves.csv
- Failed configurations: Vector Only
- Failure count: 1
- Likely diagnosis: Structured data retrieval weakness
- Evidence: The expected source 'leaves.csv' exists with 210 indexed chunks. The evaluation did not retrieve the expected source within its evaluated results.
- Recommended fix: Use exact employee ID or name filtering against structured records. Add metadata filtering and consider a direct SQL or CSV lookup for exact values.

## Overall findings

The current index contains HR policy PDFs and employee and leave CSV data. It does not contain a payslip source, net_salary field, or bonus field. Payroll questions therefore cannot be answered reliably from the current index.

Employee and leave data sources are present. Their failed retrievals indicate a likely structured-data retrieval or ranking weakness, rather than missing source files.

Recommended improvements include exact record lookup, employee ID filtering, metadata filtering, and structured database integration. These are likely diagnoses; inspect actual retrieved chunks to confirm individual root causes.
