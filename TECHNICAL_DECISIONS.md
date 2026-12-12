# Technical Decisions - FinPulse

| Decision | Why | Alternatives | Trade-off |
|---|---|---|---|
| Pandas for processing | Taught in the course; fast enough for thousands of rows; expressive joins/groupby | Polars, DuckDB, pure Python | Memory-bound; row loops in reconcile pass 1 |
| Everything read as text, parsed in validation | Failures become named rule violations with row numbers | `dtype` inference | Slightly more code |
| JSON config for rules | Editable without code; no extra dependency | YAML, Python settings | No comments in JSON |
| Integer cents for comparisons | Avoids float equality bugs | `Decimal` | Needs rounding step |
| Severity levels (error/warning/info) | Not every flaw should drop a record | Reject everything | Rules need documentation |
| Median-based outlier rule | Robust to outliers; easy to explain | z-score, IQR, ML | Weak for tiny groups (fallback to global median) |
| Reject, don't delete | Auditability | Silent drop | Larger outputs |
| Streamlit + Plotly | Quick, interactive, Python-only | Dash, Flask+JS, notebooks | Reruns script per interaction |
| unittest-style tests | Run with pytest *or* stdlib | pytest fixtures | Slightly more verbose |

## Known limitations
One-to-one matching only; MM/DD/YYYY assumption; single currency; thresholds are illustrative; Parquet and UI not exercised in the build environment; whole-file memory loading.
