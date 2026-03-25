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

    st.title("📊 RFQ — Request For Quote Comparison")
    st.markdown("**Compare vendor quotes side-by-side to make the best procurement decision**")
    st.markdown("---")

    # ── Item selector ─────────────────────────────────────────────────────────
    items = rfq["item"].unique().tolist()
    selected_item = st.selectbox("📦 Select Item to Compare Quotes", items)

    item_rfq = rfq[rfq["item"] == selected_item].copy()
    item_rfq = item_rfq.sort_values("total_quote")

    # ── Best vendor highlight ──────────────────────────────────────────────────
    best_price  = item_rfq.iloc[0]
    best_score  = item_rfq.sort_values("vendor_score", ascending=False).iloc[0]

    c1,c2,c3,c4 = st.columns(4)
    c1.metric("📦 Item",              selected_item)
    c2.metric("📦 Quantity Required", f"{item_rfq['quantity'].iloc[0]} units")
    c3.metric("💰 Lowest Quote",      f"₹{best_price['total_quote']:,.0f}", help=f"From {best_price['vendor_name']}")
    c4.metric("⭐ Best Vendor Score", f"{best_score['vendor_score']}/100", help=f"From {best_score['vendor_name']}")

    st.markdown("---")

    # ── Quote comparison chart ─────────────────────────────────────────────────
    col1, col2 = st.columns(2)

    with col1:
        fig = px.bar(item_rfq, x="vendor_name", y="total_quote",
                     color="total_quote", color_continuous_scale="Blues_r",
                     title=f"Total Quote Comparison — {selected_item}",
                     labels={"vendor_name":"Vendor","total_quote":"Total Quote (₹)"},
                     text="total_quote")
        fig.update_traces(texttemplate="₹%{text:,.0f}", textposition="outside")
        fig.update_layout(height=380, showlegend=False, xaxis_tickangle=-20)
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        fig2 = go.Figure()
        fig2.add_trace(go.Bar(name="Quality Score",   x=item_rfq["vendor_name"], y=item_rfq["quality_score"],  marker_color="#2ecc71"))
        fig2.add_trace(go.Bar(name="Delivery Score",  x=item_rfq["vendor_name"], y=item_rfq["delivery_score"], marker_color="#3498db"))
        fig2.add_trace(go.Bar(name="Vendor Score",    x=item_rfq["vendor_name"], y=item_rfq["vendor_score"],   marker_color="#9b59b6"))
        fig2.update_layout(title="Vendor Performance Scores", barmode="group",
                           height=380, xaxis_tickangle=-20)
        st.plotly_chart(fig2, use_container_width=True)

    # ── Scatter: Price vs Score ────────────────────────────────────────────────
    fig3 = px.scatter(item_rfq, x="total_quote", y="vendor_score",
                      size="discount_pct", color="lead_time",
                      hover_name="vendor_name",
                      title="💡 Price vs Vendor Score (size = discount %, color = lead time)",
                      labels={"total_quote":"Total Quote (₹)","vendor_score":"Vendor Score",
                              "lead_time":"Lead Time (days)"},
                      color_continuous_scale="RdYlGn_r")
    fig3.update_layout(height=360)
    st.plotly_chart(fig3, use_container_width=True)

    # ── Full RFQ table ─────────────────────────────────────────────────────────
    st.markdown("**📋 Detailed RFQ Comparison Table**")
    display = item_rfq[[
        "vendor_name","base_price","discount_pct","quoted_price",
        "total_quote","lead_time","quality_score","delivery_score",
        "vendor_score","payment_terms"
    ]].copy()

    display["base_price"]   = display["base_price"].apply(lambda x: f"₹{x:,.0f}")
    display["quoted_price"] = display["quoted_price"].apply(lambda x: f"₹{x:,.0f}")
    display["total_quote"]  = display["total_quote"].apply(lambda x: f"₹{x:,.0f}")
    display["discount_pct"] = display["discount_pct"].apply(lambda x: f"{x:.1f}%")

    display.columns = ["Vendor","Base Price","Discount","Unit Price",
                       "Total Quote","Lead Time","Quality","Delivery",
                       "Score","Payment Terms"]

    # Highlight recommended vendor
    st.dataframe(display, use_container_width=True, hide_index=True)

    # ── Recommendation box ─────────────────────────────────────────────────────
    st.markdown("---")
    st.markdown("### 🤖 Procurement Recommendation")

    # Score-weighted recommendation
    item_rfq["composite"] = (
        item_rfq["vendor_score"] * 0.45 +
        (1 - (item_rfq["total_quote"] / item_rfq["total_quote"].max())) * 100 * 0.35 +
        (1 - (item_rfq["lead_time"]   / item_rfq["lead_time"].max()))   * 100 * 0.20
    )
    recommended = item_rfq.sort_values("composite", ascending=False).iloc[0]

    st.success(f"""
    ✅ **Recommended Vendor: {recommended['vendor_name']}**

    - 💰 Total Quote: **₹{recommended['total_quote']:,.0f}** ({recommended['discount_pct']:.1f}% discount)
    - ⭐ Vendor Score: **{recommended['vendor_score']}/100**
    - 🚚 Lead Time: **{recommended['lead_time']} days**
    - 💳 Payment Terms: **{recommended['payment_terms']}**

    *Recommendation based on weighted scoring: 45% vendor score + 35% price competitiveness + 20% lead time*
    """)
