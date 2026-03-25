"""
Procurement & Vendor Management System
Author: Tanay Shrivastava
A multi-page procurement dashboard for managing vendors, purchase orders,
RFQ comparisons, budget tracking, and spend analytics.
"""

import streamlit as st

st.set_page_config(
    page_title="Procurement & Vendor Management System",
    page_icon="🛒",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ── Custom CSS ────────────────────────────────────────────────────────────────
st.markdown("""
<style>
    [data-testid="stSidebar"] { background-color: #1a1f2e; }
    [data-testid="stSidebar"] * { color: #e0e0e0 !important; }
    .kpi-box {
        background: linear-gradient(135deg, #1e3a5f, #2d6a9f);
        border-radius: 12px; padding: 18px; text-align: center; color: white;
        box-shadow: 0 4px 12px rgba(0,0,0,0.15);
    }
    .kpi-value { font-size: 2rem; font-weight: 700; }
    .kpi-label { font-size: 0.85rem; opacity: 0.85; margin-top: 4px; }
    .status-approved  { color: #2ecc71; font-weight: 600; }
    .status-pending   { color: #f39c12; font-weight: 600; }
    .status-rejected  { color: #e74c3c; font-weight: 600; }
    .stDataFrame { border-radius: 8px; }
</style>
""", unsafe_allow_html=True)

# ── Sidebar Navigation ────────────────────────────────────────────────────────
st.sidebar.markdown("## 🛒 ProcureTrack Pro")
st.sidebar.markdown("**Vendor & Procurement System**")
st.sidebar.markdown("---")

pages = {
    "🏠 Executive Dashboard":   "dashboard",
    "🏭 Vendor Management":     "vendors",
    "📋 Purchase Orders":       "purchase_orders",
    "📊 RFQ Comparison":        "rfq",
    "💰 Budget & Spend":        "budget",
    "⚠️ Alerts & Reports":      "alerts",
}

selection = st.sidebar.radio("Navigate to", list(pages.keys()))
st.sidebar.markdown("---")
st.sidebar.markdown("**Built by:** Tanay Shrivastava")
st.sidebar.markdown("[LinkedIn](https://linkedin.com/in/tanayshrivastava-cse) | [GitHub](https://github.com/tanaygt)")

# ── Page Routing ──────────────────────────────────────────────────────────────
page = pages[selection]

if page == "dashboard":
    from dashboard import show
    show()
elif page == "vendors":
    from vendors import show
    show()
elif page == "purchase_orders":
    from purchase_orders import show
    show()
elif page == "rfq":
    from rfq import show
    show()
elif page == "budget":
    from budget import show
    show()
elif page == "alerts":
    from alerts import show
    show()
