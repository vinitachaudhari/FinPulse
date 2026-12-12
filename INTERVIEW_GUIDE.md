# Interview Guide - FinPulse

> **Make it yours.** These projects are teaching scaffolds. Before you put one on your CV, read every module, run it, break it on purpose, change something meaningful (a rule, a metric, a chart), and be able to explain each design choice in your own words. In interviews, be transparent about what you built, what was provided in the course, and what is simulated or future work. Never claim production use, users, or performance numbers you did not measure.

## 30-second pitch
FinPulse is a finance-operations workspace that ingests two messy transaction sources, validates and normalizes them with configurable rules, reconciles them on explicit keys, flags anomalies with transparent rules, and lets an analyst investigate any record from a Streamlit dashboard. It runs offline on synthetic data and produces deterministic CSV/JSON/Parquet outputs.

## Two-minute technical explanation
The pipeline has five steps. Ingestion loads a ledger CSV and bank JSON as text with row numbers. Validation normalizes IDs, dates, amounts and categories and applies rules; errors reject a record with reasons, warnings flag it, exact duplicates are removed, and conflicting duplicates are rejected. Anomaly detection applies three configurable rules (large vs category median, same-day look-alikes, high account-day frequency). Reconciliation matches by reference first, then by account+amount+date for unique candidates, and classifies each record as matched, requires_investigation or unmatched. Finally summaries and a quality report are written to processed/ and outputs/, raw files are never modified, and the Streamlit app presents KPIs, an explorer with record drill-down, reconciliation views, data quality and downloads.

## What each module does
| Module | Responsibility |
|---|---|
| `ingestion.py` | Reads CSV/JSON as text, enforces size limit, adds `source_row`. |
| `validation.py` | Normalization + data-quality rules; returns clean, rejected, issues. |
| `anomalies.py` | Three transparent rule-based flags. |
| `reconcile.py` | Two-pass reconciliation with status/reason. |
| `analytics.py` | Summaries, KPIs, quality report. |
| `storage.py` | Atomic CSV/JSON/Parquet writers. |
| `pipeline.py` | Orchestrates everything; returns `PipelineResult`. |
| `app.py` | Streamlit UI only. |

## Architecture in an interview (how to say it)
Say: 'Raw files are read-only inputs. A pure-Python pipeline package turns them into processed and output artifacts, and a thin Streamlit layer reads the pipeline result. Configuration drives every rule.' Then draw the diagram in ARCHITECTURE.md.

## Data flow in one breath
CSV/JSON -> text DataFrames with row numbers -> normalized columns -> validation issues (error/warning/info) -> clean / rejected -> anomaly flags + reconciliation against bank -> summaries and KPIs -> CSV/JSON(/Parquet) + dashboard.

## Why these tools
Pandas for tabular cleaning and joins; NumPy-backed vectorized operations for speed and clarity; Streamlit for a fast interactive UI; Plotly for hover/zoom charts; pathlib for portable paths; JSON for editable rules; unittest-compatible tests that pytest also runs.

## Five important technical decisions
1. **Explicit duplicate semantics** - separating duplicate events, conflicts and look-alikes avoids silently deleting valid transactions.
2. **Config-driven rules** - thresholds, categories, aliases and tolerances live in `config/config.json`, so behaviour changes without code edits.
3. **Two-pass reconciliation** - reference match first (precise), fallback only for unique candidates (safe), everything else goes to a human.
4. **Reject, don't delete** - every rejected row is preserved with source row and reasons.
5. **Deterministic outputs** - sorted writes, config+input hashing and atomic file replacement make reruns comparable.

## Ten likely questions (with model answers)
**Q1. Why not just call drop_duplicates()?**

Because 'duplicate' has two meanings. The same `txn_id` with identical content is one business event delivered twice, so later copies are removed (logged as `duplicate_event`). The same `txn_id` with *different* content is a conflict, so every copy is rejected for investigation. Records that merely look alike (same account, merchant, date and amount, different IDs) are NOT duplicates; they raise a `repeated_similar` anomaly flag but stay in the data.

**Q2. Which keys do you reconcile on and what are the limits?**

Pass 1 uses the shared reference (`txn_id` = `ledger_ref`). Pass 2, for bank rows lacking a reference, uses account + exact amount + date within a tolerance, and only auto-matches when the pairing is unique on both sides. Limits: amount/date/account is not a unique identifier, so look-alike transactions can be ambiguous (these go to `requires_investigation`), and bank posting delays beyond the tolerance look like unmatched pairs.

**Q3. How do you make runs deterministic?**

No wall-clock or random values enter the outputs: data is sorted explicitly before writing, rules are pure functions of data + config, and the `run_id` is a SHA-256 of the input bytes and config. A test runs the pipeline twice and compares file hashes.

**Q4. Why store amounts as integer cents as well as floats?**

Floating-point comparison is unreliable for money. Reconciliation compares `amount_cents` integers (with a configurable tolerance in cents), while `amount` stays for display and summaries.

**Q5. Why read everything as text first?**

Typing at ingestion hides problems: `'N/A'` would silently become NaN or crash. Reading as text and parsing in the validation stage lets each failure be recorded with a rule name and the original row number.

**Q6. Why median-based anomaly thresholds?**

A transaction is 'large' if it exceeds N x the median of its category (falling back to the global median for small groups). The median is not dragged up by the very outliers we want to find, unlike the mean. The rule is a transparent heuristic, configurable in `config.json`, and explicitly not ML fraud detection.

**Q7. How do you handle ambiguous dates like 03/04/2024?**

The configured format list is tried in order and `%m/%d/%Y` is the documented interpretation for slash dates. That is an assumption stated in the data dictionary; a production system would require ISO-8601 from the source or a per-source setting.

**Q8. Where did you use vectorization, and where not?**

Normalization, validation, anomaly rules and summaries are vectorized Pandas. Reconciliation pass 1 iterates rows because each outcome needs a reason text and is easier to explain; it could be rewritten as merges. At 1-2k rows it runs in well under a second; I would vectorize before scaling.

**Q9. How do you guarantee no rows are lost?**

A test asserts `raw_rows == clean + rejected + duplicate_events_removed`. Rejected rows keep their `source_row` and reasons in `transactions_rejected`.

**Q10. Why do ledger rejects show up as unmatched bank records?**

A bank record whose ledger counterpart failed validation has nothing to match against. That is correct and useful: it points the analyst from the exception back to the rejected ledger row.

More questions: [docs/interview_questions.md](docs/interview_questions.md).

## Five realistic failure scenarios
1. **Missing/invalid amount or date** -> record rejected with rule name; run continues.
2. **Same ID, different content** -> all copies rejected as `conflicting_duplicate_id`.
3. **Bank record with no reference** -> fallback match only if unique; otherwise investigation.
4. **Wrong columns in an uploaded file** -> `IngestionError` with the missing column names shown in the UI.
5. **Non-UTF-8 CSV** -> falls back to latin-1 with a warning; unparseable JSON gives a clear error.

## Three realistic improvements for a future version
1. Vectorize reconciliation pass 1 and add many-to-one (split payment) matching.
2. Add per-source schema contracts and a run-history table to compare quality over time.
3. Add a rules editor in the UI that writes a validated config and shows the impact before applying it.

## What must change before production
Authentication and role-based access, durable storage and audit trail, orchestrated scheduling and monitoring, source-system contracts, privacy/compliance review, performance testing on real volumes, and business sign-off on anomaly thresholds.

## Skills this project demonstrates
Python (functions, dataclasses, type hints), Pandas cleaning/joins/groupby, NumPy-backed vectorization, Data validation design, Reconciliation logic, File I/O: CSV, JSON, Parquet, Streamlit/Plotly dashboards, Unit testing, Logging and error handling, Deterministic, idempotent pipelines

## Suggested GitHub repository description
> Reconciliation and data-quality workspace for finance ops: validate, reconcile, flag anomalies and investigate transactions (synthetic data, Python, Pandas, Streamlit).

**Topics:** python, pandas, data-engineering, reconciliation, data-quality, streamlit, etl, portfolio-project

## Checklist before publishing
- [ ] Replace `<YOUR NAME>` in `LICENSE` and `pyproject.toml`; read the license terms.
- [ ] Run the app and tests on your own machine; paste *your* real test output in the README.
- [ ] Capture screenshots into `docs/screenshots/` and link them in the README (none are shipped - none could be generated here).
- [ ] Change at least one rule/metric/page and document it in the README "What I changed" section.
- [ ] Keep the "synthetic data / simulated" labels. Do not remove limitations.
- [ ] Confirm no `.env`, logs or database files are committed (`git status`).
- [ ] Be ready to explain every file. If you cannot, simplify it until you can.
