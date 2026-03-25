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

    st.title("🏭 Vendor Management")
    st.markdown("**Manage, evaluate, and compare all suppliers in one place**")
    st.markdown("---")

    # ── Filters ───────────────────────────────────────────────────────────────
    col1, col2, col3 = st.columns(3)
    cat_filter    = col1.selectbox("Category", ["All"] + sorted(vendors["category"].unique().tolist()))
    status_filter = col2.selectbox("Status",   ["All", "Active", "Inactive"])
    score_min     = col3.slider("Min Vendor Score", 0, 100, 50)

    df = vendors.copy()
    if cat_filter    != "All":   df = df[df["category"] == cat_filter]
    if status_filter == "Active":   df = df[df["active"] == True]
    if status_filter == "Inactive": df = df[df["active"] == False]
    df = df[df["vendor_score"] >= score_min]

    st.markdown(f"**Showing {len(df)} vendors**")

    # ── Vendor Scorecard Chart ─────────────────────────────────────────────────
    col1, col2 = st.columns(2)

    with col1:
        fig = px.bar(df.sort_values("vendor_score", ascending=True),
                     x="vendor_score", y="vendor_name", orientation="h",
                     color="vendor_score", color_continuous_scale="RdYlGn",
                     title="Vendor Scores (Quality + Delivery + Price)",
                     labels={"vendor_score":"Score","vendor_name":"Vendor"})
        fig.update_layout(height=420, showlegend=False)
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        fig2 = px.scatter(df, x="lead_time_days", y="quality_score",
                          color="vendor_score", size="total_orders",
                          hover_name="vendor_name",
                          color_continuous_scale="RdYlGn",
                          title="Lead Time vs Quality Score",
                          labels={"lead_time_days":"Lead Time (Days)",
                                  "quality_score":"Quality Score"})
        fig2.update_layout(height=420)
        st.plotly_chart(fig2, use_container_width=True)

    # ── Radar chart for selected vendor ───────────────────────────────────────
    st.markdown("**🔍 Vendor Deep-Dive (Radar Analysis)**")
    selected = st.selectbox("Select Vendor to Analyse", df["vendor_name"].tolist())
    v = df[df["vendor_name"] == selected].iloc[0]

    categories_radar = ["Quality", "Delivery", "Price Index", "Score", "Order Volume"]
    order_vol_norm   = round(v["total_orders"] / vendors["total_orders"].max() * 100, 1)
    values = [v["quality_score"], v["delivery_score"],
              v["price_index"],   v["vendor_score"], order_vol_norm]

    fig_radar = go.Figure(go.Scatterpolar(
        r=values + [values[0]],
        theta=categories_radar + [categories_radar[0]],
        fill="toself",
        fillcolor="rgba(45,106,159,0.25)",
        line=dict(color="#2d6a9f", width=2),
        name=selected
    ))
    fig_radar.update_layout(
        polar=dict(radialaxis=dict(visible=True, range=[0,100])),
        title=f"Performance Radar — {selected}",
        height=400
    )
    st.plotly_chart(fig_radar, use_container_width=True)

    # ── Vendor Table ──────────────────────────────────────────────────────────
    st.markdown("**📋 Full Vendor Directory**")
    display = df[[
        "vendor_id","vendor_name","category","country","payment_terms",
        "lead_time_days","quality_score","delivery_score","vendor_score",
        "total_orders","active"
    ]].copy()
    display["active"] = display["active"].map({True:"✅ Active", False:"❌ Inactive"})
    display["contract_value"] = vendors.loc[display.index, "contract_value"].apply(lambda x: f"₹{x:,.0f}")
    display.columns = ["ID","Vendor","Category","Country","Payment Terms",
                       "Lead Time","Quality","Delivery","Score","Orders","Status","Contract Value"]
    st.dataframe(display, use_container_width=True, hide_index=True, height=350)

    # ── Add New Vendor Form ────────────────────────────────────────────────────
    st.markdown("---")
    st.markdown("**➕ Onboard New Vendor**")
    with st.expander("Click to expand vendor onboarding form"):
        c1,c2,c3 = st.columns(3)
        new_name     = c1.text_input("Vendor Name")
        new_cat      = c2.selectbox("Category", sorted(vendors["category"].unique().tolist()), key="ncat")
        new_country  = c3.selectbox("Country", ["India","China","USA","Germany","Vietnam"], key="ncountry")
        c4,c5,c6    = st.columns(3)
        new_lead     = c4.number_input("Lead Time (days)", 1, 60, 7)
        new_payment  = c5.selectbox("Payment Terms", ["Net 30","Net 45","Net 60","Advance"], key="npay")
        new_quality  = c6.slider("Quality Score", 0, 100, 75)

        if st.button("✅ Submit Vendor", type="primary"):
            if new_name:
                st.success(f"✅ Vendor **{new_name}** successfully submitted for approval! (Demo mode — not saved)")
            else:
                st.warning("Please enter a vendor name.")
