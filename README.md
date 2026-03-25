# 🛒 Procurement & Vendor Management System

> An industry-level, multi-page Procurement dashboard built with Python and Streamlit — covering vendor management, purchase order tracking, RFQ comparison, budget analytics, and automated alerts.

![Python](https://img.shields.io/badge/Python-3.10+-blue?logo=python)
![Streamlit](https://img.shields.io/badge/Streamlit-Latest-red?logo=streamlit)
![Plotly](https://img.shields.io/badge/Plotly-Latest-purple?logo=plotly)
![License](https://img.shields.io/badge/License-MIT-green)

---

## 🚀 Live Demo

> Deploy on [Streamlit Cloud](https://streamlit.io/cloud) for free in 5 minutes.

---

## 📊 Module Overview

| Page | Features |
|---|---|
| **🏠 Executive Dashboard** | KPIs, spend trend, category split, budget utilization, top vendors |
| **🏭 Vendor Management** | Vendor scorecard, radar analysis, deep-dive, onboarding form |
| **📋 Purchase Orders** | PO register, status tracking, department spend, raise new PO |
| **📊 RFQ Comparison** | Side-by-side quote analysis, AI-powered vendor recommendation |
| **💰 Budget & Spend** | Gauge charts, spend heatmap, category trends, top POs |
| **⚠️ Alerts & Reports** | Overdue POs, unpaid invoices, budget risk, vendor issues |

---

## 🛠️ Tech Stack

- **Python** — core language
- **Pandas** — data manipulation
- **NumPy** — numerical computation
- **Plotly** — interactive visualizations (bar, pie, scatter, radar, gauge, heatmap)
- **Streamlit** — multi-page web dashboard

---

## 📁 Project Structure

```
procurement-system/
│
├── app.py                        # Main app with sidebar navigation
├── data_engine.py                # Synthetic data generator
├── requirements.txt
├── README.md
└── pages_content/
    ├── __init__.py
    ├── dashboard.py              # Executive overview
    ├── vendors.py                # Vendor management + radar chart
    ├── purchase_orders.py        # PO tracking + raise PO form
    ├── rfq.py                    # RFQ comparison + recommendation engine
    ├── budget.py                 # Budget gauges + spend heatmap
    └── alerts.py                 # Automated alerts + health report
```

---

## ⚡ Quick Start

```bash
git clone https://github.com/tanaygt/procurement-system.git
cd procurement-system
pip install -r requirements.txt
streamlit run app.py
```

Opens at `http://localhost:8501`

---

## 💡 Key Business Features

- **RFQ Recommendation Engine** — weighted scoring (45% vendor score + 35% price + 20% lead time) to auto-recommend best vendor
- **Budget Gauge Alerts** — visual gauges turn red when utilization exceeds 90%
- **Vendor Radar Chart** — 5-dimension performance analysis per vendor
- **Spend Heatmap** — Department × Category spend matrix for cost visibility
- **Automated Alert System** — flags overdue deliveries, unpaid invoices, and budget risks

---

## 📬 Contact

**Tanay Shrivastava**
- 🔗 [LinkedIn](https://linkedin.com/in/tanayshrivastava-cse)
- 💻 [GitHub](https://github.com/tanaygt)
- 📧 shrivastavatanay22@gmail.com

---

## 📄 License

MIT License
