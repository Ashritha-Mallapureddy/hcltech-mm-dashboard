"""Optional Streamlit review of the HCLTech MM KPI sample."""

from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"

st.set_page_config(page_title="HCLTech MM KPI sample", layout="wide")
st.title("HCLTech Supply Chain Analyst sample")
st.caption(
    "Synthetic SAP S/4HANA Materials Management sample for Apr 2025 – Mar 2026. "
    "Not an HCLTech export and not an official HCLTech dashboard."
)

if not (DATA / "vw_po_line.csv").exists():
    st.error("Run python3 src/build.py first.")
    st.stop()

po = pd.read_csv(DATA / "vw_po_line.csv")
inv = pd.read_csv(DATA / "vw_inventory.csv")
ex = pd.read_csv(DATA / "exceptions.csv")

months = ["All"] + sorted(po["year_month"].unique())
plants = ["All"] + sorted(po["city"].unique())
categories = ["All", "Technology", "Business Services"]

c1, c2, c3 = st.columns(3)
month = c1.selectbox("Month", months)
plant = c2.selectbox("Plant", plants)
category = c3.selectbox("Category", categories)

po_f = po.copy()
inv_f = inv.copy()
if month != "All":
    po_f = po_f[po_f["year_month"] == month]
if plant != "All":
    po_f = po_f[po_f["city"] == plant]
    inv_f = inv_f[inv_f["city"] == plant]
if category != "All":
    po_f = po_f[po_f["category"] == category]
    inv_f = inv_f[inv_f["category"] == category]

k1, k2, k3, k4 = st.columns(4)
k1.metric("PO lines", f"{len(po_f):,}")
k2.metric("Confirmation SLA", f"{100 * po_f['confirmation_sla_flag'].mean():.1f}%" if len(po_f) else "—")
k3.metric("OTIF", f"{100 * po_f['otif_flag'].mean():.1f}%" if len(po_f) else "—")
k4.metric("Stock value", f"₹{inv_f['stock_value'].sum():,.0f}")

left, right = st.columns(2)
if len(po_f):
    trend = (
        po_f.groupby("year_month", as_index=False)[["confirmation_sla_flag", "otif_flag"]]
        .mean()
        .assign(
            confirmation_sla_pct=lambda d: 100 * d["confirmation_sla_flag"],
            otif_pct=lambda d: 100 * d["otif_flag"],
        )
    )
    left.plotly_chart(
        px.line(trend, x="year_month", y=["confirmation_sla_pct", "otif_pct"], markers=True),
        use_container_width=True,
    )
    right.plotly_chart(
        px.bar(
            po_f.groupby("city", as_index=False)["net_value"].sum(),
            x="city",
            y="net_value",
        ),
        use_container_width=True,
    )

st.subheader("Open exceptions")
st.dataframe(ex[ex["status"] == "Open"].head(40), use_container_width=True)
