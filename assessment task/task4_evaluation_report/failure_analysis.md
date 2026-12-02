# Task 4 – Failure Analysis

## 1. Objective

Analyze three weak evaluation cases, identify their failure types, and implement one targeted improvement.

## 2. Failure Case 1 – Employee 101 Leave Balance

**Question:** What is the remaining annual leave balance for employee 101?

**Expected result:** 15 days.

**Observed result:**
- Vector Only returned the correct answer: 15 days.
- Hybrid + Cross-Encoder returned "I don't know."
- The retrieved sources included employee_data.xlsx.
- Hit@3 was True.

**Failure type:** Generation / evidence-use failure.

**Root cause:** The correct source was retrieved, but the generation stage did not successfully use the exact employee leave record.

## 3. Failure Case 2 – HR-204 Leave Balance

**Question:** Find information about HR-204 and its leave balance.

**Expected result:** 14 days remaining.

**Observed result:**
- Vector Only returned the correct answer: 14 days.
- Hybrid + Cross-Encoder returned "I don't know."
- The retrieved sources included employee_data.xlsx.
- Hit@3 was True.

**Failure type:** Generation / evidence-use failure.

**Root cause:** The relevant source appeared in the retrieved results, but the exact leave-balance evidence was not successfully used during answer generation.

## 4. Failure Case 3 – Workplace Safety Responsibilities

**Question:** What are the workplace safety responsibilities?

**Observed result:**
- Vector Only included unrelated password and multi-factor authentication requirements.
- Hybrid + Cross-Encoder included unrelated remote-work and attendance rules.
- Both returned Hit@3 = True.

**Failure type:** Retrieval-context noise and answer-grounding failure.

**Root cause:** The retrieved handbook context contained information beyond the specific workplace safety question, and the generated answer included some unrelated details.

## 5. Targeted Improvement

A targeted structured-data lookup will be used for employee leave-balance questions.

Instead of relying only on semantic ranking, the improvement will:
1. Identify the employee ID in the question.
2. Search indexed Excel chunks for that employee's exact leave record.
3. Extract the remaining_days value.
4. Return the answer directly from the matching record.

This avoids depending on the ranking of unrelated policy or handbook chunks.

## 6. Expected Improvement

The targeted lookup should return:
- Employee 101: 15 remaining days.
- HR-204: 14 remaining days.

The original retrieval pipeline remains unchanged. The targeted lookup is an additional approach for structured employee leave questions.
