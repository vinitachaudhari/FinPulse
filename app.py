"""FinPulse - Streamlit workspace.  Launch:  streamlit run app.py
All business logic lives in src/finpulse; this file only handles presentation."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))

import pandas as pd  # noqa: E402
import plotly.express as px  # noqa: E402
import streamlit as st  # noqa: E402

from finpulse.ingestion import IngestionError  # noqa: E402
from finpulse.pipeline import run_pipeline  # noqa: E402
from finpulse.utils import load_config  # noqa: E402

st.set_page_config(page_title="FinPulse", page_icon="💠", layout="wide")
NAVY, TEAL, AMBER, RED = "#0B2545", "#13A89E", "#E8A33D", "#D1495B"
st.markdown(f"""<style>
.block-container {{padding-top:1.4rem; max-width:1250px}}
.kpi {{background:#fff;border:1px solid #E3E8EF;border-left:5px solid {TEAL};border-radius:8px;padding:12px 16px}}
.kpi .l {{font-size:.72rem;letter-spacing:.06em;text-transform:uppercase;color:#5B6B7F}}
.kpi .v {{font-size:1.55rem;font-weight:700;color:{NAVY}}}
.kpi.warn {{border-left-color:{AMBER}}} .kpi.bad {{border-left-color:{RED}}}
h1,h2,h3 {{color:{NAVY}}}
</style>""", unsafe_allow_html=True)


def kpi(col, label, value, kind=""):
    col.markdown(f'<div class="kpi {kind}"><div class="l">{label}</div><div class="v">{value}</div></div>',
                 unsafe_allow_html=True)


def to_csv_bytes(df: pd.DataFrame) -> bytes:
    return df.to_csv(index=False).encode("utf-8")


@st.cache_data(show_spinner=False)
def run_sample():
    return run_pipeline(ROOT / "data/raw/source_a_ledger.csv", ROOT / "data/raw/source_b_bank.json",
                        load_config(), write=False)


def run_uploaded(ledger_file, bank_file):
    up = ROOT / "data" / "uploads"
    up.mkdir(parents=True, exist_ok=True)
    paths = []
    for f in (ledger_file, bank_file):
        dest = up / Path(f.name).name  # basename only: no path traversal
        dest.write_bytes(f.getvalue())
        paths.append(dest)
    return run_pipeline(paths[0], paths[1], load_config(), write=False)


st.sidebar.markdown(f"## 💠 FinPulse\n<span style='color:#5B6B7F'>Financial operations workspace</span>",
                    unsafe_allow_html=True)
mode = st.sidebar.radio("Data source", ["Bundled synthetic sample", "Upload my own files"])
res = None
if mode.startswith("Bundled"):
    with st.spinner("Running pipeline on sample data..."):
        res = run_sample()
else:
    lf = st.sidebar.file_uploader("Ledger (CSV)", type=["csv"])
    bf = st.sidebar.file_uploader("Bank (JSON/CSV)", type=["json", "csv"])
    if lf and bf:
        try:
            with st.spinner("Validating and reconciling..."):
                res = run_uploaded(lf, bf)
            st.sidebar.success("Pipeline completed")
        except IngestionError as exc:
            st.sidebar.error(f"Could not process files: {exc}")
    else:
        st.info("Upload a ledger CSV and a bank file (see docs/data_dictionary.md for the expected columns), "
                "or switch to the bundled sample.")
if res is None:
    st.stop()

page = st.sidebar.radio("Workspace", ["Overview", "Transaction Explorer", "Reconciliation", "Data Quality", "Exports"])
st.sidebar.caption(f"Run ID `{res.run_id}` · {res.elapsed_seconds:.2f}s · synthetic data only")
k = res.kpis

if page == "Overview":
    st.title("Overview")
    st.caption("Rule-based analytics on synthetic data. Anomaly flags are transparent heuristics, not ML fraud detection.")
    c = st.columns(5)
    kpi(c[0], "Clean transactions", f"{k['clean_transactions']:,}")
    kpi(c[1], "Net amount", f"${k['net_amount']:,.0f}")
    kpi(c[2], "Match rate", f"{k['match_rate_pct']}%", "warn" if k["match_rate_pct"] < 95 else "")
    kpi(c[3], "Need investigation", k["requires_investigation"] + k["unmatched"], "bad")
    kpi(c[4], "Anomaly flags", k["anomaly_flags"], "warn")
    st.write("")
    a, b = st.columns([3, 2])
    d = res.by_date.copy(); d["date"] = pd.to_datetime(d["date"])
    fig = px.line(d, x="date", y="gross_amount", title="Daily gross amount", color_discrete_sequence=[TEAL])
    a.plotly_chart(fig, use_container_width=True)
    cat = px.bar(res.by_category, x="net_amount", y="category", orientation="h", title="Net amount by category",
                 color_discrete_sequence=[NAVY])
    b.plotly_chart(cat, use_container_width=True)
    st.subheader("Flagged transactions")
    if res.anomalies.empty:
        st.success("No anomaly rules fired.")
    else:
        st.dataframe(res.anomalies, use_container_width=True, hide_index=True)

elif page == "Transaction Explorer":
    st.title("Transaction Explorer")
    df = res.clean
    f1, f2, f3 = st.columns(3)
    cats = f1.multiselect("Category", sorted(df["category"].unique()))
    accts = f2.multiselect("Account", sorted(df["account_id"].unique()))
    lo, hi = float(df["amount"].min()), float(df["amount"].max())
    amt = f3.slider("Amount range", lo, hi, (lo, hi))
    q = st.text_input("Search transaction ID or merchant")
    view = df[df["amount"].between(*amt)]
    if cats: view = view[view["category"].isin(cats)]
    if accts: view = view[view["account_id"].isin(accts)]
    if q: view = view[view["txn_id"].str.contains(q.upper(), na=False) | view["merchant"].str.contains(q, case=False, na=False)]
    st.caption(f"{len(view):,} of {len(df):,} transactions")
    if view.empty:
        st.warning("No transactions match these filters.")
    else:
        st.dataframe(view.drop(columns=["amount_raw", "category_raw"]), use_container_width=True, hide_index=True)
        pick = st.selectbox("Investigate a transaction", view["txn_id"].tolist())
        st.markdown("**Record**"); st.json(view[view.txn_id == pick].iloc[0].astype(str).to_dict())
        st.markdown("**Anomaly rules fired**")
        st.dataframe(res.anomalies[res.anomalies.txn_id == pick], hide_index=True, use_container_width=True)
        st.markdown("**Reconciliation outcome**")
        st.dataframe(res.reconciliation[res.reconciliation.txn_id == pick], hide_index=True, use_container_width=True)

elif page == "Reconciliation":
    st.title("Reconciliation")
    st.caption("Pass 1: txn_id = ledger_ref. Pass 2: account + exact amount + date within tolerance, unique pairs only.")
    c = st.columns(4)
    kpi(c[0], "Matched", k["matched"]); kpi(c[1], "Investigate", k["requires_investigation"], "warn")
    kpi(c[2], "Unmatched", k["unmatched"], "bad"); kpi(c[3], "Match rate", f"{k['match_rate_pct']}%")
    st.write("")
    st.plotly_chart(px.bar(res.by_status, x="reason", y="records", color="status", title="Outcome by reason",
                           color_discrete_map={"matched": TEAL, "requires_investigation": AMBER, "unmatched": RED}),
                    use_container_width=True)
    status = st.multiselect("Status", ["matched", "requires_investigation", "unmatched"],
                            default=["requires_investigation", "unmatched"])
    st.dataframe(res.reconciliation[res.reconciliation.status.isin(status)], use_container_width=True, hide_index=True)

elif page == "Data Quality":
    st.title("Data Quality")
    q = res.quality
    c = st.columns(4)
    kpi(c[0], "Raw rows", f"{q['raw_rows']:,}"); kpi(c[1], "Clean", f"{q['clean_pct']}%")
    kpi(c[2], "Rejected", q["rejected_rows"], "bad"); kpi(c[3], "Duplicate events removed", q["duplicate_events_removed"], "warn")
    st.write("")
    rules = pd.DataFrame(q["rules"])
    if not rules.empty:
        st.plotly_chart(px.bar(rules, x="records", y="rule", color="severity", orientation="h",
                               color_discrete_map={"error": RED, "warning": AMBER, "info": TEAL}), use_container_width=True)
    st.subheader("Rejected records (with reasons)")
    st.dataframe(res.rejected, use_container_width=True, hide_index=True)
    st.subheader("All issues")
    sev = st.multiselect("Severity", ["error", "warning", "info"], default=["error", "warning"])
    st.dataframe(res.issues[res.issues.severity.isin(sev)], use_container_width=True, hide_index=True)

else:
    st.title("Exports")
    st.caption("Downloads are generated from the current run. Running `python run.py` also writes CSV/JSON(/Parquet) files to outputs/.")
    items = {"Clean transactions": res.clean, "Rejected records": res.rejected, "Reconciliation": res.reconciliation,
             "Exceptions": res.reconciliation[res.reconciliation.status != "matched"], "Anomalies": res.anomalies,
             "Summary by category": res.by_category, "Summary by date": res.by_date}
    for name, df in items.items():
        a, b, c = st.columns([3, 1, 1])
        a.write(f"**{name}** · {len(df):,} rows")
        b.download_button("CSV", to_csv_bytes(df), f"{name.lower().replace(' ', '_')}.csv", "text/csv", key=f"c{name}")
        c.download_button("JSON", df.to_json(orient="records", date_format="iso"),
                          f"{name.lower().replace(' ', '_')}.json", "application/json", key=f"j{name}")
