"""
data_engine.py
Generates all synthetic procurement data used across pages.
Call get_data() to receive all dataframes.
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random

np.random.seed(42)
random.seed(42)

# ── Constants ─────────────────────────────────────────────────────────────────
CATEGORIES   = ["IT Equipment", "Office Supplies", "Raw Materials",
                 "Logistics Services", "Maintenance & Repair"]

VENDORS = {
    "IT Equipment":        ["TechNova Pvt Ltd", "DigiPro Supplies", "CoreTech Solutions"],
    "Office Supplies":     ["OfficeHub India",  "StationMart Co.", "PaperPlus Ltd"],
    "Raw Materials":       ["MetalForge Ltd",   "PolyPack Exports", "AgriSource India"],
    "Logistics Services":  ["SwiftMove Logistics", "CargoLink India", "LastMile Express"],
    "Maintenance & Repair":["FixIt Services",   "TechRepair Pro",  "MaintenX India"],
}

DEPARTMENTS = ["Operations", "IT", "Finance", "HR", "Procurement", "Logistics"]
PO_STATUS   = ["Approved", "Pending", "Rejected", "Under Review"]
PO_WEIGHTS  = [0.55, 0.25, 0.10, 0.10]


# ── 1. VENDOR MASTER ──────────────────────────────────────────────────────────
def generate_vendors() -> pd.DataFrame:
    rows = []
    vid  = 1
    for cat, vlist in VENDORS.items():
        for vname in vlist:
            quality   = round(random.uniform(60, 98), 1)
            delivery  = round(random.uniform(55, 97), 1)
            price_idx = round(random.uniform(60, 95), 1)
            # Composite vendor score (weighted)
            score = round(quality * 0.40 + delivery * 0.35 + price_idx * 0.25, 1)
            rows.append({
                "vendor_id":        f"V{vid:03d}",
                "vendor_name":      vname,
                "category":         cat,
                "contact_email":    f"procurement@{vname.lower().replace(' ','')}.com",
                "country":          random.choice(["India","China","USA","Germany","Vietnam"]),
                "payment_terms":    random.choice(["Net 30","Net 45","Net 60","Advance"]),
                "lead_time_days":   random.randint(3, 21),
                "quality_score":    quality,
                "delivery_score":   delivery,
                "price_index":      price_idx,
                "vendor_score":     score,
                "total_orders":     random.randint(10, 200),
                "contract_value":   round(random.uniform(50000, 2000000), 2),
                "active":           random.choice([True, True, True, False]),
                "onboarded_date":   (datetime(2020,1,1) + timedelta(days=random.randint(0,1000))).strftime("%Y-%m-%d"),
            })
            vid += 1
    return pd.DataFrame(rows)


# ── 2. PURCHASE ORDERS ────────────────────────────────────────────────────────
def generate_purchase_orders(vendors_df: pd.DataFrame, n: int = 300) -> pd.DataFrame:
    rows = []
    start = datetime(2024, 1, 1)

    for i in range(n):
        vendor     = vendors_df.sample(1).iloc[0]
        order_date = start + timedelta(days=random.randint(0, 364))
        lead_time  = vendor["lead_time_days"]
        expected   = order_date + timedelta(days=int(lead_time))
        delay_days = random.randint(-3, 10)
        actual     = expected + timedelta(days=delay_days)
        status     = random.choices(PO_STATUS, weights=PO_WEIGHTS)[0]
        qty        = random.randint(1, 100)
        unit_price = round(random.uniform(500, 50000), 2)

        rows.append({
            "po_id":          f"PO-{2024}-{i+1:04d}",
            "vendor_id":      vendor["vendor_id"],
            "vendor_name":    vendor["vendor_name"],
            "category":       vendor["category"],
            "department":     random.choice(DEPARTMENTS),
            "order_date":     order_date,
            "expected_date":  expected,
            "actual_date":    actual,
            "delay_days":     max(0, delay_days),
            "on_time":        1 if delay_days <= 0 else 0,
            "status":         status,
            "quantity":       qty,
            "unit_price":     unit_price,
            "total_value":    round(qty * unit_price, 2),
            "payment_status": random.choice(["Paid", "Unpaid", "Partial"]),
            "invoice_no":     f"INV-{random.randint(10000,99999)}",
        })

    df = pd.DataFrame(rows)
    df["order_date"]    = pd.to_datetime(df["order_date"])
    df["expected_date"] = pd.to_datetime(df["expected_date"])
    df["actual_date"]   = pd.to_datetime(df["actual_date"])
    return df


# ── 3. RFQ (REQUEST FOR QUOTE) DATA ──────────────────────────────────────────
def generate_rfq(vendors_df: pd.DataFrame) -> pd.DataFrame:
    items = [
        ("Laptop 15-inch",    "IT Equipment",       80),
        ("Office Chair",      "Office Supplies",    50),
        ("Steel Rods (ton)",  "Raw Materials",      20),
        ("Freight Service",   "Logistics Services",  1),
        ("HVAC Maintenance",  "Maintenance & Repair", 1),
    ]
    rows = []
    rfq_id = 1
    for item_name, cat, qty in items:
        cat_vendors = vendors_df[vendors_df["category"] == cat]
        for _, v in cat_vendors.iterrows():
            base_price  = round(random.uniform(5000, 80000), 2)
            discount    = round(random.uniform(0, 15), 1)
            final_price = round(base_price * (1 - discount / 100), 2)
            rows.append({
                "rfq_id":        f"RFQ-{rfq_id:03d}",
                "item":          item_name,
                "category":      cat,
                "quantity":      qty,
                "vendor_id":     v["vendor_id"],
                "vendor_name":   v["vendor_name"],
                "base_price":    base_price,
                "discount_pct":  discount,
                "quoted_price":  final_price,
                "total_quote":   round(final_price * qty, 2),
                "lead_time":     v["lead_time_days"],
                "quality_score": v["quality_score"],
                "delivery_score":v["delivery_score"],
                "vendor_score":  v["vendor_score"],
                "payment_terms": v["payment_terms"],
            })
            rfq_id += 1
    return pd.DataFrame(rows)


# ── 4. BUDGET DATA ────────────────────────────────────────────────────────────
def generate_budget(po_df: pd.DataFrame) -> pd.DataFrame:
    budgets = {
        "IT Equipment":         2000000,
        "Office Supplies":       500000,
        "Raw Materials":        3000000,
        "Logistics Services":   1500000,
        "Maintenance & Repair":  800000,
    }
    rows = []
    for cat, budget in budgets.items():
        spent = po_df[
            (po_df["category"] == cat) & (po_df["status"] == "Approved")
        ]["total_value"].sum()
        rows.append({
            "category":       cat,
            "annual_budget":  budget,
            "spent":          round(spent, 2),
            "remaining":      round(budget - spent, 2),
            "utilization_pct":round((spent / budget) * 100, 1),
        })
    return pd.DataFrame(rows)


# ── MASTER ────────────────────────────────────────────────────────────────────
def get_data():
    vendors = generate_vendors()
    orders  = generate_purchase_orders(vendors, 300)
    rfq     = generate_rfq(vendors)
    budget  = generate_budget(orders)
    return vendors, orders, rfq, budget
