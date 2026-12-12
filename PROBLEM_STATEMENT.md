# Problem Statement - FinPulse

## Business context
Finance and operations teams receive transaction extracts from several systems (an internal ledger, a bank feed). Before anyone can trust a balance or sign off a close, the two views must be cleaned and reconciled.

## Problem definition
Given a messy ledger file and a bank file, produce (1) a trustworthy transaction set, (2) a reconciliation outcome per record, (3) a short list of items a human must investigate, and (4) a quality report that explains what was rejected and why.

## Target users
Finance operations analysts, reconciliation specialists, data engineers supporting finance, and (for this portfolio) interviewers evaluating data-engineering fundamentals.

## Existing pain points
Duplicate rows that are sometimes harmless and sometimes conflicting; inconsistent date/amount/category formats; silent deletion of bad rows; reconciliation done by hand in spreadsheets; no explanation for why a record was flagged.

## Functional requirements
FR1 load CSV/JSON (and upload via UI). FR2 normalize dates, amounts, IDs, categories. FR3 configurable quality rules with severities. FR4 detect missing values, invalid amounts, malformed rows, duplicates, inconsistent categories. FR5 explainable anomaly rules. FR6 two-source reconciliation with matched/unmatched/investigate statuses. FR7 quality report with counts, percentages, reasons. FR8 summaries by date/category/status. FR9 dashboard with KPIs, filters, charts, tables, drill-down. FR10 exports (CSV, JSON, Parquet when available). FR11 raw/processed/output separation.

## Non-functional requirements
Deterministic reruns; runs on a laptop in seconds; no network; no secrets; clear error messages; tests need no network; modular code; documented limits.

## Scope
In: the features above on synthetic data. **Out:** real bank integrations, payments, general ledger posting, multi-currency conversion, split/many-to-one matching, authentication, ML models, database storage.

## Acceptance criteria
1. `python run.py` completes and writes the documented files. 2. Re-running yields byte-identical processed/output files. 3. Rejected + clean + duplicates removed = raw rows. 4. Every non-matched record has a reason. 5. UI pages load and downloads work. 6. All tests pass offline.

## Business value (qualitative)
Faster, more consistent reconciliation; fewer silent data losses; auditable reasons for every exception. No quantitative benefit is claimed.

## Assumptions
Single currency (USD); slash dates are MM/DD/YYYY; transaction IDs identify business events; bank posting is within 3 days of the ledger date; thresholds are illustrative, not industry benchmarks.
