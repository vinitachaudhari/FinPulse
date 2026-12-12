# Architecture - FinPulse

```mermaid
flowchart LR
  A[data/raw/source_a_ledger.csv] --> I[ingestion.py<br/>text load + source_row]
  B[data/raw/source_b_bank.json] --> I
  I --> V[validation.py<br/>normalize + rules]
  V -->|clean| AN[anomalies.py]
  V -->|rejected + issues| Q[analytics.py<br/>quality report]
  V -->|clean| RC[reconcile.py<br/>2-pass matching]
  I -->|bank| RC
  AN --> S[analytics.py<br/>summaries + KPIs]
  RC --> S
  Q --> ST[storage.py<br/>atomic writes]
  S --> ST
  ST --> P[data/processed]
  ST --> O[outputs/]
  P --> UI[app.py Streamlit]
  O --> UI
  S --> UI
```

## Components
| Component | Responsibility |
|---|---|
| `ingestion.py` | Safe file loading (size limit, encoding fallback, JSON shape check). |
| `validation.py` | Parsing, normalization, rule evaluation, duplicate semantics. |
| `anomalies.py` | Transparent rules; each flag carries an explanation. |
| `reconcile.py` | Reference match, then unique fallback match, then leftovers. |
| `analytics.py` | Summaries, KPIs, quality report (pure functions). |
| `storage.py` | Atomic CSV/JSON/Parquet writing. |
| `pipeline.py` | Orchestration, run fingerprint, returns `PipelineResult`. |
| `app.py` | Presentation only. |

## Data flow
Raw text -> typed normalized frame (dates/amounts/IDs/categories) -> issues table (long format: row, rule, severity, detail) -> clean/rejected split -> anomaly and reconciliation tables -> summaries -> files.

## Input contracts
Ledger (CSV): `txn_id, account_id, txn_date, amount, currency, category, merchant` (+ optional `description`). Bank (JSON list or `{"records": [...]}` or CSV): `bank_ref, ledger_ref, account, posted_date, amount, currency` (+ optional `memo`). Missing required columns raise `IngestionError`.

## Output contracts
`data/processed/transactions_clean|rejected`, `outputs/{quality_issues, anomalies, reconciliation, exceptions, summary_by_date, summary_by_category, summary_by_status}` as `.csv`/`.json`(/`.parquet`), plus `outputs/run_summary.json`. Schemas: [docs/data_dictionary.md](docs/data_dictionary.md).

## Error handling
Expected problems become data (rejected rows with reasons). Structural problems (missing file/columns, bad JSON, oversize) raise `IngestionError`, caught at the CLI/UI boundary. No blanket `except`.

## Storage design
Raw: read-only. Processed: cleaned/rejected transactions. Outputs: analysis artifacts. Files are written atomically; names are fixed, so reruns overwrite rather than accumulate.

## Scalability considerations
Today: in-memory Pandas for up to ~50 MB inputs. Next steps: chunked ingestion, DuckDB/Polars, database-backed joins, partitioned Parquet, scheduled orchestration (future work, not implemented).
