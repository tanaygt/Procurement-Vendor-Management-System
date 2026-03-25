import streamlit as st
import pandas as pd
import plotly.express as px
import sys, os
sys.path.append(os.path.dirname(os.path.dirname(__file__)))
from data_engine import get_data

@st.cache_data
def load():
    return get_data()

def show():
    vendors, orders, rfq, budget = load()

    st.title("📋 Purchase Order Management")
    st.markdown("**Track, filter, and analyse all purchase orders across departments**")
    st.markdown("---")

    # ── Filters ───────────────────────────────────────────────────────────────
    c1,c2,c3,c4 = st.columns(4)
    status_f = c1.multiselect("PO Status", orders["status"].unique().tolist(),
                               default=orders["status"].unique().tolist())
    dept_f   = c2.multiselect("Department", orders["department"].unique().tolist(),
                               default=orders["department"].unique().tolist())
    cat_f    = c3.multiselect("Category", orders["category"].unique().tolist(),
                               default=orders["category"].unique().tolist())
    pay_f    = c4.multiselect("Payment", orders["payment_status"].unique().tolist(),
                               default=orders["payment_status"].unique().tolist())

    df = orders[
        orders["status"].isin(status_f) &
        orders["department"].isin(dept_f) &
        orders["category"].isin(cat_f) &
        orders["payment_status"].isin(pay_f)
    ]

    # ── KPIs ──────────────────────────────────────────────────────────────────
    c1,c2,c3,c4 = st.columns(4)
    c1.metric("📋 Total POs",       f"{len(df):,}")
    c2.metric("💰 Total Value",     f"₹{df['total_value'].sum()/1e6:.2f}M")
    c3.metric("⏱ Avg Delay (days)", f"{df['delay_days'].mean():.1f}d")
    c4.metric("✅ On-Time Rate",    f"{round(df['on_time'].mean()*100,1)}%")

    st.markdown("---")

    # ── Charts ────────────────────────────────────────────────────────────────
    col1, col2 = st.columns(2)

    with col1:
        status_counts = df["status"].value_counts().reset_index()
        status_counts.columns = ["Status","Count"]
        colors = {"Approved":"#2ecc71","Pending":"#f39c12",
                  "Rejected":"#e74c3c","Under Review":"#3498db"}
        fig = px.bar(status_counts, x="Status", y="Count",
                     color="Status", color_discrete_map=colors,
                     title="PO Status Breakdown")
        fig.update_layout(height=320, showlegend=False)
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        dept_spend = df[df["status"]=="Approved"].groupby("department")["total_value"].sum().reset_index()
        fig2 = px.pie(dept_spend, names="department", values="total_value",
                      title="Spend by Department", hole=0.4,
                      color_discrete_sequence=px.colors.qualitative.Pastel)
        fig2.update_layout(height=320)
        st.plotly_chart(fig2, use_container_width=True)

    # ── Monthly PO trend ──────────────────────────────────────────────────────
    monthly = df.copy()
    monthly["month"] = monthly["order_date"].dt.to_period("M").astype(str)
    trend = monthly.groupby(["month","status"]).size().reset_index(name="count")
    fig3 = px.bar(trend, x="month", y="count", color="status",
                  title="Monthly PO Volume by Status",
                  color_discrete_map={"Approved":"#2ecc71","Pending":"#f39c12",
                                      "Rejected":"#e74c3c","Under Review":"#3498db"})
    fig3.update_layout(height=300)
    st.plotly_chart(fig3, use_container_width=True)

    # ── PO Table ──────────────────────────────────────────────────────────────
    st.markdown("**📋 Purchase Order Register**")
    search = st.text_input("🔍 Search by PO ID or Vendor name")
    display = df.copy()
    if search:
        display = display[
            display["po_id"].str.contains(search, case=False) |
            display["vendor_name"].str.contains(search, case=False)
        ]

    display_cols = display[[
        "po_id","vendor_name","category","department",
        "order_date","status","quantity","total_value",
        "delay_days","on_time","payment_status"
    ]].copy()
    display_cols["order_date"]   = display_cols["order_date"].dt.strftime("%Y-%m-%d")
    display_cols["total_value"]  = display_cols["total_value"].apply(lambda x: f"₹{x:,.0f}")
    display_cols["on_time"]      = display_cols["on_time"].map({1:"✅ Yes", 0:"❌ No"})
    display_cols.columns = ["PO ID","Vendor","Category","Dept","Order Date",
                             "Status","Qty","Value","Delay Days","On Time","Payment"]
    st.dataframe(display_cols, use_container_width=True, height=400, hide_index=True)

    # ── Create PO form ─────────────────────────────────────────────────────────
    st.markdown("---")
    st.markdown("**➕ Raise New Purchase Order**")
    with st.expander("Click to raise a new PO"):
        c1,c2     = st.columns(2)
        po_vendor = c1.selectbox("Select Vendor", vendors["vendor_name"].tolist(), key="po_v")
        po_dept   = c2.selectbox("Department", ["Operations","IT","Finance","HR","Procurement","Logistics"], key="po_d")
        c3,c4     = st.columns(2)
        po_qty    = c3.number_input("Quantity", 1, 1000, 10)
        po_price  = c4.number_input("Unit Price (₹)", 100, 500000, 5000)
        st.write(f"**Estimated PO Value: ₹{po_qty * po_price:,.0f}**")
        if st.button("🚀 Submit PO for Approval", type="primary"):
            st.success(f"✅ PO submitted for **{po_vendor}** worth **₹{po_qty*po_price:,.0f}** — Pending approval. (Demo mode)")
