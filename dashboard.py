import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import sys, os
sys.path.append(os.path.dirname(os.path.dirname(__file__)))
from data_engine import get_data

@st.cache_data
def load():
    return get_data()

def show():
    vendors, orders, rfq, budget = load()

    st.title("🏠 Executive Procurement Dashboard")
    st.markdown("**Real-time overview of procurement operations, spend, and vendor performance**")
    st.markdown("---")

    # ── KPIs ──────────────────────────────────────────────────────────────────
    approved = orders[orders["status"] == "Approved"]
    total_spend      = approved["total_value"].sum()
    total_pos        = len(orders)
    approval_rate    = round(len(approved) / total_pos * 100, 1)
    on_time_rate     = round(approved["on_time"].mean() * 100, 1)
    active_vendors   = len(vendors[vendors["active"] == True])
    avg_vendor_score = round(vendors["vendor_score"].mean(), 1)
    pending_pos      = len(orders[orders["status"] == "Pending"])
    total_budget     = budget["annual_budget"].sum()
    budget_util      = round(total_spend / total_budget * 100, 1)

    c1,c2,c3,c4 = st.columns(4)
    c1.metric("💰 Total Spend (Approved)", f"₹{total_spend/1e6:.2f}M")
    c2.metric("📋 Total POs Raised",       f"{total_pos:,}")
    c3.metric("✅ PO Approval Rate",        f"{approval_rate}%", delta=f"{approval_rate-80:.1f}% vs target")
    c4.metric("🚚 On-Time Delivery",        f"{on_time_rate}%",  delta=f"{on_time_rate-90:.1f}% vs SLA", delta_color="inverse")

    c5,c6,c7,c8 = st.columns(4)
    c5.metric("🏭 Active Vendors",    f"{active_vendors}")
    c6.metric("⭐ Avg Vendor Score",  f"{avg_vendor_score}/100")
    c7.metric("⏳ Pending Approvals", f"{pending_pos}", delta="Needs action", delta_color="inverse")
    c8.metric("📊 Budget Utilization",f"{budget_util}%", delta=f"{budget_util-75:.1f}% vs plan", delta_color="inverse")

    st.markdown("---")

    # ── Spend trend + Category split ──────────────────────────────────────────
    col1, col2 = st.columns(2)

    with col1:
        monthly = approved.copy()
        monthly["month"] = monthly["order_date"].dt.to_period("M").astype(str)
        trend = monthly.groupby("month")["total_value"].sum().reset_index()
        trend.columns = ["Month", "Spend"]
        fig = px.area(trend, x="Month", y="Spend",
                      title="📈 Monthly Procurement Spend Trend",
                      color_discrete_sequence=["#2d6a9f"])
        fig.update_layout(height=320, yaxis_tickformat="₹,.0f")
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        cat_spend = approved.groupby("category")["total_value"].sum().reset_index()
        fig2 = px.pie(cat_spend, names="category", values="total_value",
                      title="💼 Spend by Category",
                      color_discrete_sequence=px.colors.qualitative.Set2,
                      hole=0.45)
        fig2.update_layout(height=320)
        st.plotly_chart(fig2, use_container_width=True)

    # ── Budget utilization bar ─────────────────────────────────────────────────
    st.markdown("**📊 Budget Utilization by Category**")
    fig3 = go.Figure()
    fig3.add_trace(go.Bar(name="Spent",     x=budget["category"], y=budget["spent"],         marker_color="#2d6a9f"))
    fig3.add_trace(go.Bar(name="Remaining", x=budget["category"], y=budget["remaining"],      marker_color="#a8d5f5"))
    fig3.update_layout(barmode="stack", height=300,
                       yaxis_title="Amount (₹)", xaxis_title="Category")
    st.plotly_chart(fig3, use_container_width=True)

    # ── Top vendors table ──────────────────────────────────────────────────────
    st.markdown("**🏆 Top 5 Vendors by Score**")
    top5 = vendors.sort_values("vendor_score", ascending=False).head(5)[
        ["vendor_name","category","vendor_score","quality_score","delivery_score","total_orders"]
    ].rename(columns={
        "vendor_name":"Vendor","category":"Category",
        "vendor_score":"Score","quality_score":"Quality",
        "delivery_score":"Delivery","total_orders":"Orders"
    })
    st.dataframe(top5, use_container_width=True, hide_index=True)
