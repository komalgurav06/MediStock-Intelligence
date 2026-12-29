# MediStock Intelligence

**Pharmacy Expiry, Demand Forecasting & Inventory Optimization System**

An advanced Data Analytics + Predictive Decision-Support project for a real pharmacy business problem: balancing **medicine expiry/overstock** against **stockouts**.

> **Current status — Milestone 1 (documentation only):** the requirements, architecture, data sources plan, data dictionary, status tracker, and decision log are written. **No application code, dataset, database, trained model, dashboard, or computed result exists yet.** No commits or pushes have been made for this milestone.

---

## The Problem

Pharmacies lose money in two connected ways:

- **Overstock → Expiry:** buying more than demand causes medicines to expire and become waste.
- **Understock → Stockout:** not replenishing high-demand medicines in time causes missed sales and dissatisfied customers.

Holding more stock reduces stockout risk but increases expiry risk; holding less does the opposite. MediStock Intelligence is designed to manage this trade-off using sales history, batches and expiry dates, supplier lead times, seasonal demand, and cost data.

The system is intended to **predict** demand, **prevent** expiry and stockout risks, and **optimize** purchasing and inventory. It is a decision-support tool only — it never prescribes medicines, gives dosages, or overrides medical/safety rules.

---

## Scope: First Version vs Full Target

| Parameter | First version (v1, planned) | Full target (from the PDFs) |
| --- | --- | --- |
| Branches | **1** | 5 |
| Medicine SKUs | **20** | 200 |
| Historical period | **3 years** | 3 years |
| Suppliers | To be defined in M02 | 15–25 |
| Data origin | **100% synthetic, clearly labelled** | Hybrid: verified public + synthetic |
| Modules | Foundation + small verifiable dataset | All 8 functional modules |
| Dashboard | Not yet built | 11-file Streamlit blueprint |

Full-target sizes are **planning targets from the PDFs, not actual data volume**. No public dataset has been downloaded or verified, and no synthetic rows have been generated yet. All first-version data will carry `is_synthetic = TRUE` and `data_source = 'synthetic'`.

---

## Documentation Index

| File | What it contains |
| --- | --- |
| [SRS.md](SRS.md) | Complete functional (FR-01–FR-10) and non-functional requirements, 8 modules, stakeholder roles, KPI formulas, out-of-scope rules |
| [ARCHITECTURE.md](ARCHITECTURE.md) | Six analytical layers, data flow, tech stack, PostgreSQL design, event-based stock ledger, FEFO, model pipeline, folder structure |
| [DATASET_SOURCES.md](DATASET_SOURCES.md) | First-version synthetic-only plan, provenance fields, unverified candidate public sources, realism rules, size targets |
| [DATA_DICTIONARY.md](DATA_DICTIONARY.md) | Table/column definitions, types, keys, constraints, stock movement types, derived metric formulas, PDF discrepancies |
| [IMPLEMENTATION_STATUS.md](IMPLEMENTATION_STATUS.md) | Current status, DA-02 M01–M10 roadmap, DA-01 7-milestone cross-reference, next milestone, portfolio checklist |
| [DECISIONS.md](DECISIONS.md) | Decision log (D-01–D-16), five non-negotiable rules, discrepancy and risk registers |

Reference PDFs (local only, ignored by `.gitignore`): `docs/DA - 01.pdf` and `docs/DA - 02.pdf`.

**Project decisions added to the docs (D-17–D-22, not PDF content):** 3-year v1 history; a planned daily synthetic demand table (`demand_qty`, `sold_qty`, `lost_qty` with `sold_qty + lost_qty = demand_qty`); `expected_date` and `received_date` on `purchases`; `sales.recorded_at` distinct from provenance `created_at`; signed `stock_movements.quantity` with nullable `sale_item_id` and `remaining_qty` calculated from movements; and correction that `reliability` comes from DA-01 §5, not DA-02 §3.3. See `DECISIONS.md`.

---

## Planned Technology Stack

Python · Pandas · NumPy · SQL / PostgreSQL · Matplotlib · Seaborn · Plotly · SciPy · Statsmodels · Scikit-learn · XGBoost · Streamlit · JupyterLab · Pytest · Git/GitHub.

`requirements.txt` already pins these dependencies for the environment and is not modified in Milestone 1.

---

## Getting Started (Beginner-Friendly)

1. **Read the docs first**, in this order: `SRS.md` → `ARCHITECTURE.md` → `DATA_DICTIONARY.md` → `DATASET_SOURCES.md` → `DECISIONS.md` → `IMPLEMENTATION_STATUS.md`.
2. **Python environment:** a `.venv/` may already exist locally. To create one yourself and install the pinned packages:
   ```powershell
   python -m venv .venv
   .venv\Scripts\python -m pip install -r requirements.txt
   ```
3. **There is nothing to run yet.** No `app.py`, notebook, SQL script, or test exists in Milestone 1 — the next step (DA-02 M02) is dataset acquisition/generation with provenance.

---

## Roadmap Snapshot

Primary tracker: DA-02 **M01 Foundation** (current) → M02 Dataset → M03 Database & ETL → M04 EDA → M05 Forecasting → M06 Stockout & Expiry → M07 Inventory Optimization → M08 Financial & Scenario Analytics → M09 Streamlit Dashboard → M10 Testing & Portfolio Delivery.

DA-01's 7-milestone numbering is cross-referenced in `IMPLEMENTATION_STATUS.md`.

---

## Honesty & Safety Notes

- **No fake real-world results:** no forecast accuracy, expiry loss, stockout count, or savings has been measured.
- **Synthetic data is clearly marked:** v1 data is generated, not collected from a real pharmacy.
- **No invented public sources or licenses:** candidate sources are listed as "to investigate" only.
- **No medical advice:** this project supports inventory decisions, not clinical decisions.
- **No license file has been added** in this milestone; do not assume a license for third-party sources until verified.
