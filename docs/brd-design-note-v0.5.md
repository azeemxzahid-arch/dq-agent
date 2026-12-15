# Data Quality Agent — BRD and Design Note for v0.5

## 1. Business Requirements Document

### Problem

v0.1 profiles a messy transaction file and reports missing values, duplicates, broken amounts and dates, and business-rule failures. It works on the sample file, but it assumes the sample column names. On an unseen file using `payment_ref`, `posted_on`, and `value`, the generic checks worked, then the program failed because it was looking for `transaction_id`.

A data analyst does not always receive files in the same shape. v0.5 should look at a new transaction-style CSV, propose what each column represents, confirm that with the user, run the checks, and explain what needs attention first.

### Users

- A data or BI analyst checking a file before reporting or reconciliation.
- A data owner or business user who needs the issues in plain English.
- Later, a public demo user working only with synthetic data.

Real bank or customer data is not part of this project.

### What v0.5 must do

1. Profile the full CSV: rows, columns, types, missing values, duplicates, distinct counts, and numeric/date parse rates.
2. Propose column roles — ID, customer, date, amount, currency, status, branch/location — with evidence and confidence.
3. Let the user approve or correct the mapping before column-specific checks run.
4. Propose business rules, but require user approval before enforcing them.
5. Run checks in pandas. Pandas owns counts, failing row indexes, example IDs, and the score.
6. Send only verified profile and check results to the LLM for a ranked, plain-English explanation.
7. Save a report separating verified facts from explanation.
8. Handle missing, empty, malformed, or unusable files with clear messages, not tracebacks.
9. Keep a run log of the approved mapping, rules, results, and score.

### Scope

**v0.5:** transaction-style CSVs, profile-first mapping, human approval, approved checks, explanation, score, error handling, configuration, secrets discipline, and evaluation.

**v1.0:** Gradio Web UI, public Hugging Face Spaces deployment, tool-calling loop, demo video, and showcase.

**Out of scope:** cleaning or rewriting source data, fully automatic business-rule invention, sensitive data, writing back to source systems, and replacing the data owner's judgement.

### Controls

The agent may propose a rule; a person approves it. A negative amount may be an error, refund, or reversal — the file alone cannot decide. The same applies to duplicates and allowed status or currency values.

The LLM must not invent counts, columns, IDs, or rules. Full rows should not be sent to the LLM. Example values will be limited and masked where needed. The public demo will use synthetic data only and warn against uploading sensitive files.

### Acceptance criteria

1. **Sample file:** 43×7; check counts 6, 3, 2, 1, 2, 2, 2; 26 of 43 rows clean; score 60.5%.
2. **Wild file:** 16×7; missing `client_no` 1, `value` 2, `location` 1; extra duplicates 2; no failure because `transaction_id` is absent.
3. **Mapping:** `payment_ref`, `posted_on`, `value`, `ccy`, and `state` are proposed as ID, date, amount, currency, and status, with evidence for approval.
4. **Rules:** no business-rule check runs before user approval.
5. **Explanation:** every count and example ID matches the verified pandas results.
6. **Errors:** bad input ends with a clear message and no user-facing traceback.
7. **Security:** no secret in code or GitHub; no sensitive data in tests or demo.

## 2. AS-IS process

| Step | Analyst | Data owner / source team | Pain |
|---|---|---|---|
| Receive file | Inspects columns | Sends file, sometimes with a new layout | Names and formats change |
| Profile manually | Checks blanks, duplicates, bad values | Answers questions | Slow; issues are missed |
| Apply rules | Uses memory or old queries | Confirms meanings | Rules live in people's heads |
| Report issues | Writes counts and examples | Decides fixes | Hard to compare runs |
| Re-check | Repeats manual checks | Sends corrected file | No consistent score or trail |

The agent removes repetitive profiling and counting. It does not remove the data owner's decision.

## 3. Design note

```text
CSV -> pandas profile -> proposed mapping -> user approval
    -> proposed rules -> user approval -> pandas checks and score
    -> verified JSON -> LLM explanation -> report and run log
```

**Profile:** For each column, record name, inferred type, missing count, distinct count, numeric parse rate, date parse rate, and limited safe examples. Names are hints; behaviour matters more. Amounts should mostly parse as numbers, dates as dates, and statuses should repeat from a small set.

**Mapping:** Structured data containing source column, proposed role, confidence, and evidence. Low-confidence items are highlighted, never silently accepted.

**Configuration:** Approved mapping and rules become run configuration. Checks read configuration instead of hard-coded sample names. This is the main change from v0.1.

**Checks and score:** Each check returns name, failing IDs, and failing row indexes. Indexes matter because IDs can repeat and one row can fail several checks. Score is the percentage of rows passing all approved checks.

**LLM explanation:** Input is the verified profile, approved mapping/rules, counts, capped example IDs, and score. Output is structured: summary, ranked issues, business impact, and next action. The program validates counts and IDs before showing it. If the LLM is unavailable, the deterministic report still stands.

**Errors and logging:** Expected input problems are caught and explained plainly. The log records file name, shape, approved mapping/rules, counts, score, and explanation-validation result — not full rows or secrets.

**Evaluation:** Golden tests will cover the sample file, wild file, clean file, empty file, and malformed file. Profile, mapping, counts, and score must match known answers. Explanation is checked for factual consistency, not exact wording.

**v1.0:** Add Gradio and Hugging Face Spaces after the command-line version works, with upload limits, synthetic-data warnings, and no storage of uploaded files.
