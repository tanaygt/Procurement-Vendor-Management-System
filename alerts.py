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

    st.title("⚠️ Alerts & Procurement Reports")
    st.markdown("**Automated alerts for overdue POs, budget risks, and vendor issues**")
    st.markdown("---")

    approved = orders[orders["status"] == "Approved"]
    pending  = orders[orders["status"] == "Pending"]

    # ── Alert Summary ──────────────────────────────────────────────────────────
    overdue_pos      = orders[(orders["delay_days"] > 0) & (orders["status"] == "Approved")]
    unpaid_pos       = orders[orders["payment_status"] == "Unpaid"]
    budget_risk      = budget[budget["utilization_pct"] > 85]
    low_score_vendors= vendors[vendors["vendor_score"] < 65]
    long_pending     = pending[pending["order_date"] < (pd.Timestamp.now() - pd.Timedelta(days=7))]

    c1,c2,c3,c4,c5 = st.columns(5)
    c1.metric("🚨 Overdue Deliveries",  f"{len(overdue_pos)}",       delta="Action needed", delta_color="inverse")
    c2.metric("💳 Unpaid Invoices",     f"{len(unpaid_pos)}",        delta="Payment pending", delta_color="inverse")
    c3.metric("📊 Budget Risk Cats",    f"{len(budget_risk)}",       delta=">85% utilized", delta_color="inverse")
    c4.metric("⭐ Low Score Vendors",   f"{len(low_score_vendors)}", delta="Review needed", delta_color="inverse")
    c5.metric("⏳ Stale Pending POs",   f"{len(long_pending)}",      delta=">7 days pending", delta_color="inverse")

    st.markdown("---")

    # ── Alert Tabs ────────────────────────────────────────────────────────────
    tab1, tab2, tab3, tab4 = st.tabs([
        "🚨 Overdue Deliveries",
        "💳 Unpaid Invoices",
        "📊 Budget Risk",
        "⭐ Vendor Issues"
    ])

    with tab1:
        st.markdown("**POs with delayed delivery (actual > expected date)**")
        if not overdue_pos.empty:
            disp = overdue_pos[["po_id","vendor_name","category","expected_date",
                                 "actual_date","delay_days","total_value"]].copy()
            disp["expected_date"] = disp["expected_date"].dt.strftime("%Y-%m-%d")
            disp["actual_date"]   = disp["actual_date"].dt.strftime("%Y-%m-%d")
            disp["total_value"]   = disp["total_value"].apply(lambda x: f"₹{x:,.0f}")
            disp["delay_days"]    = disp["delay_days"].apply(lambda x: f"🔴 {x}d")
            disp.columns = ["PO ID","Vendor","Category","Expected","Actual","Delay","Value"]
            st.dataframe(disp.sort_values("Delay", ascending=False),
                         use_container_width=True, hide_index=True, height=350)

            fig = px.histogram(overdue_pos, x="delay_days", nbins=15,
                               title="Distribution of Delivery Delays",
                               labels={"delay_days":"Delay (Days)"},
                               color_discrete_sequence=["#e74c3c"])
            fig.update_layout(height=280)
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.success("✅ No overdue deliveries!")

    with tab2:
        st.markdown("**POs with unpaid invoices**")
        if not unpaid_pos.empty:
            disp = unpaid_pos[["po_id","vendor_name","category","department",
                                "order_date","total_value","invoice_no"]].copy()
            disp["order_date"]  = disp["order_date"].dt.strftime("%Y-%m-%d")
            disp["total_value"] = disp["total_value"].apply(lambda x: f"₹{x:,.0f}")
            disp.columns = ["PO ID","Vendor","Category","Dept","Order Date","Amount Due","Invoice No"]
            st.dataframe(disp, use_container_width=True, hide_index=True, height=350)
            total_unpaid = unpaid_pos["total_value"].sum()
            st.warning(f"⚠️ Total outstanding payables: **₹{total_unpaid:,.0f}**")
        else:
            st.success("✅ All invoices are paid!")

    with tab3:
        st.markdown("**Categories where spend > 85% of annual budget**")
        if not budget_risk.empty:
            for _, row in budget_risk.iterrows():
                color = "🔴" if row["utilization_pct"] > 95 else "🟡"
                st.warning(
                    f"{color} **{row['category']}** — "
                    f"₹{row['spent']:,.0f} spent of ₹{row['annual_budget']:,.0f} budget "
                    f"(**{row['utilization_pct']}% utilized**, ₹{row['remaining']:,.0f} remaining)"
                )
            fig = px.bar(budget_risk, x="category", y="utilization_pct",
                         color="utilization_pct", color_continuous_scale="RdYlGn_r",
                         title="Budget Risk Categories",
                         labels={"utilization_pct":"Utilization %"})
            fig.add_hline(y=85, line_dash="dash", line_color="orange", annotation_text="85% Warning")
            fig.add_hline(y=95, line_dash="dash", line_color="red",    annotation_text="95% Critical")
            fig.update_layout(height=300)
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.success("✅ All categories within safe budget limits!")

    with tab4:
        st.markdown("**Vendors with score below 65 — flagged for review**")
        if not low_score_vendors.empty:
            disp = low_score_vendors[[
                "vendor_name","category","vendor_score","quality_score",
                "delivery_score","lead_time_days","total_orders","active"
            ]].copy()
            disp["active"] = disp["active"].map({True:"✅","False":"❌"})
            disp.columns = ["Vendor","Category","Score","Quality","Delivery",
                            "Lead Time","Orders","Active"]
            st.dataframe(disp, use_container_width=True, hide_index=True)
            st.error(f"🚨 {len(low_score_vendors)} vendors need performance review or replacement.")
        else:
            st.success("✅ All vendors performing above threshold!")

    st.markdown("---")

    # ── Procurement Health Summary ─────────────────────────────────────────────
    st.markdown("### 📄 Procurement Health Report Summary")
    total_spend = approved["total_value"].sum()
    on_time_pct = round(approved["on_time"].mean() * 100, 1)
    approval_rt = round(len(approved) / len(orders) * 100, 1)
    avg_delay   = round(orders["delay_days"].mean(), 1)

    col1, col2 = st.columns(2)
    with col1:
        st.info(f"""
        **📊 Procurement Summary (YTD)**
        - Total Approved Spend: ₹{total_spend/1e6:.2f}M
        - PO Approval Rate: {approval_rt}%
        - On-Time Delivery Rate: {on_time_pct}%
        - Average Delivery Delay: {avg_delay} days
        - Active Vendors: {len(vendors[vendors['active']==True])}
        """)
    with col2:
        st.warning(f"""
        **⚠️ Action Items**
        - 🔴 {len(overdue_pos)} overdue deliveries to follow up
        - 💳 {len(unpaid_pos)} unpaid invoices (₹{unpaid_pos['total_value'].sum()/1e6:.2f}M outstanding)
        - 📊 {len(budget_risk)} categories approaching budget limit
        - ⭐ {len(low_score_vendors)} low-scoring vendors need review
        - ⏳ {len(long_pending)} POs pending >7 days need approval
        """)
