# Five-Minute Demo Script - FinPulse

**Before the interview:** activate the venv, run `python run.py` once, then `streamlit run app.py`. Keep the terminal and browser side by side.

| Time | Do | Say |
|---|---|---|
| 0:00 | Show Overview KPIs | "This is synthetic data from two sources, a ledger and a bank feed. FinPulse validates, reconciles and flags what a human must review." |
| 0:45 | Point at match rate and 'need investigation' card | "About 91% matched automatically; the rest are explained exceptions, not silent drops." |
| 1:15 | Data Quality page; sort by rule | "Every rejected row keeps its reason. Exact duplicates were removed, but the same ID with different content was rejected, because that needs a person." |
| 2:15 | Transaction Explorer: filter Category=Travel, search a txn ID with an anomaly | "Here is one flagged transaction: the rule that fired, its explanation, and its reconciliation outcome in one place." |
| 3:15 | Reconciliation page: show `amount_mismatch` rows | "Pass one matches by reference; mismatches in amount go to investigation. Pass two only matches unique account+amount+date pairs." |
| 4:00 | Exports page: download Exceptions CSV | "Analysts get a work list. Raw files are never modified; outputs are deterministic." |
| 4:30 | **Failure scenario:** in the sidebar choose "Upload my own files", upload a CSV missing `amount` | "Bad input produces a clear message naming the missing column instead of a stack trace." Then switch back to the sample. |
| 4:45 | Close | "Rules are configurable JSON, logic is tested offline, and I know the limits: one-to-one matching, in-memory processing. Next I'd vectorize matching and add a rules editor." |

Datasets: `data/raw/source_a_ledger.csv`, `data/raw/source_b_bank.json`. Tip: have the test run (`python -m pytest -q`) ready as a closing proof.
