import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import sys, os
sys.path.append(os.path.dirname(os.path.dirname(__file__)))
from data_engine import get_data

@st.cache_data
def load():
    return get_data()

def show():
    vendors, orders, rfq, budget = load()

    st.title("💰 Budget & Spend Analytics")
    st.markdown("**Track budget utilization, spending patterns, and cost-saving opportunities**")
    st.markdown("---")

    approved = orders[orders["status"] == "Approved"]

    # ── KPIs ──────────────────────────────────────────────────────────────────
    total_budget = budget["annual_budget"].sum()
    total_spent  = budget["spent"].sum()
    total_rem    = budget["remaining"].sum()
    over_budget  = budget[budget["utilization_pct"] > 90]

    c1,c2,c3,c4 = st.columns(4)
    c1.metric("📊 Annual Budget",    f"₹{total_budget/1e6:.1f}M")
    c2.metric("💸 Total Spent",      f"₹{total_spent/1e6:.1f}M",  delta=f"{total_spent/total_budget*100:.1f}% utilized")
    c3.metric("💰 Remaining",        f"₹{total_rem/1e6:.1f}M")
    c4.metric("⚠️ Near-Limit Cats",  f"{len(over_budget)}",        delta="Above 90% utilized" if len(over_budget) > 0 else "All within limit", delta_color="inverse")

    st.markdown("---")

    # ── Budget gauge charts ────────────────────────────────────────────────────
    st.markdown("**📊 Budget Utilization by Category**")
    cols = st.columns(len(budget))
    for idx, (_, row) in enumerate(budget.iterrows()):
        color = "#e74c3c" if row["utilization_pct"] > 90 else \
                "#f39c12" if row["utilization_pct"] > 70 else "#2ecc71"
        fig = go.Figure(go.Indicator(
            mode="gauge+number",
            value=row["utilization_pct"],
            title={"text": row["category"], "font": {"size": 11}},
            number={"suffix": "%"},
            gauge={
                "axis": {"range": [0, 100]},
                "bar":  {"color": color},
                "steps": [
                    {"range": [0,  70], "color": "#eafaf1"},
                    {"range": [70, 90], "color": "#fef9e7"},
                    {"range": [90,100], "color": "#fdedec"},
                ],
                "threshold": {"line": {"color": "red","width": 3},"value": 90}
            }
        ))
        fig.update_layout(height=220, margin=dict(t=50,b=10,l=10,r=10))
        cols[idx].plotly_chart(fig, use_container_width=True)

    # ── Spend over time by category ────────────────────────────────────────────
    st.markdown("**📈 Spend Trend by Category**")
    monthly_cat = approved.copy()
    monthly_cat["month"] = monthly_cat["order_date"].dt.to_period("M").astype(str)
    trend = monthly_cat.groupby(["month","category"])["total_value"].sum().reset_index()
    fig2 = px.line(trend, x="month", y="total_value", color="category",
                   markers=True,
                   title="Monthly Spend per Category",
                   labels={"total_value":"Spend (₹)","month":"Month"})
    fig2.update_layout(height=360)
    st.plotly_chart(fig2, use_container_width=True)

    # ── Dept spend heatmap ─────────────────────────────────────────────────────
    st.markdown("**🗂️ Department × Category Spend Heatmap**")
    heatmap_data = approved.groupby(["department","category"])["total_value"].sum().reset_index()
    pivot = heatmap_data.pivot(index="department", columns="category", values="total_value").fillna(0)
    fig3 = px.imshow(pivot, color_continuous_scale="Blues",
                     title="Spend Heatmap (₹)",
                     labels={"color":"Spend (₹)"})
    fig3.update_layout(height=360)
    st.plotly_chart(fig3, use_container_width=True)

    # ── Budget table ───────────────────────────────────────────────────────────
    st.markdown("**📋 Budget Summary Table**")
    disp = budget.copy()
    disp["annual_budget"] = disp["annual_budget"].apply(lambda x: f"₹{x:,.0f}")
    disp["spent"]         = disp["spent"].apply(lambda x: f"₹{x:,.0f}")
    disp["remaining"]     = disp["remaining"].apply(lambda x: f"₹{x:,.0f}")
    disp["utilization_pct"] = disp["utilization_pct"].apply(
        lambda x: f"🔴 {x}%" if x > 90 else f"🟡 {x}%" if x > 70 else f"🟢 {x}%"
    )
    disp.columns = ["Category","Annual Budget","Spent","Remaining","Utilization"]
    st.dataframe(disp, use_container_width=True, hide_index=True)

    # ── Top cost items ─────────────────────────────────────────────────────────
    st.markdown("**🏆 Top 10 Highest Value POs**")
    top10 = approved.nlargest(10, "total_value")[[
        "po_id","vendor_name","category","department","total_value","order_date"
    ]].copy()
    top10["total_value"] = top10["total_value"].apply(lambda x: f"₹{x:,.0f}")
    top10["order_date"]  = top10["order_date"].dt.strftime("%Y-%m-%d")
    top10.columns = ["PO ID","Vendor","Category","Department","Value","Date"]
    st.dataframe(top10, use_container_width=True, hide_index=True)
