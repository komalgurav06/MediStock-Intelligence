# Software Requirements Specification (SRS)

**Project:** MediStock Intelligence  
**Subtitle:** Pharmacy Expiry, Demand Forecasting & Inventory Optimization System  
**Document status:** Milestone 1 draft (DA-02 M01 / DA-01 Milestone 1)  
**Source documents:** `docs/DA - 01.pdf`, `docs/DA - 02.pdf`  
**Current release scope:** Documentation only — no application code, database, dataset, or computed results exist yet.

---

## 1. Document Purpose

This SRS defines the complete functional and non-functional requirements for MediStock Intelligence, plus the boundaries of the first working data version. It is written so that a developer or AI coding agent can read it and understand the requirements, data relationships, analytical objectives, and implementation limits before any code is written.

Two scopes are kept separate throughout this project:

| Scope | Definition | Status |
| --- | --- | --- |
| **First version (v1) data scope** | 1 branch, 20 medicines, 3 years of historical data, **100% synthetic** | Planned for a later milestone (DA-02 M02) |
| **Full target (later goal)** | All 8 functional modules, 3 years, 200 medicine SKUs, 5 branches, 15–25 suppliers, hybrid public + synthetic data, 11-file Streamlit dashboard blueprint | Target, not yet built |

> **Honesty rule:** Every number, KPI, chart, and model result described in this document is a *requirement or plan*, not a measured result. No analytics have been run.

---

## 2. Project Overview

### 2.1 Project Name and Type

- **Name:** MediStock Intelligence
- **Type:** Advanced Data Analytics and Predictive Decision-Support System
- **Domain:** Pharmaceutical inventory management
- **Classification:** Advanced Data Analytics | Predictive Analytics | Machine Learning | Business Intelligence | Inventory Optimization

### 2.2 Problem Statement

Pharmacies, clinics, and healthcare inventory departments face difficulties managing medicine stock because of unpredictable demand, seasonal variations, supplier delays, poor inventory visibility, and batch-level expiry risks. Traditional inventory management relies on historical consumption or manual stock monitoring, which can cause overstocking, expired inventory, stockouts, financial losses, and inefficient purchasing decisions.

The two core problems are connected:

- **Problem 1 — Expiry & Overstock:** Buying more than demand results in expired stock and inventory loss.
- **Problem 2 — Stockout:** High-demand medicines are not replenished in time, causing unavailable medicines, missed sales, and customer dissatisfaction.

Holding extra stock to avoid stockouts increases expiry risk; holding too little to avoid expiry increases stockout risk. MediStock Intelligence is intended to manage this trade-off with data.

### 2.3 Core Objective

Build a data-driven system that analyzes pharmacy sales, inventory, medicine batch details, expiry dates, supplier lead times, and seasonal demand to predict future medicine requirements, identify expiry risks, and recommend optimal reorder quantities.

The system must answer three major questions:

1. **Predict** future medicine demand.
2. **Prevent** expiry and stockout risks.
3. **Optimize** purchasing and inventory.

### 2.4 Project Objectives

1. Analyze historical medicine sales and inventory data.
2. Identify medicine demand patterns and seasonal variations.
3. Forecast medicine demand for upcoming periods.
4. Identify batches at risk of expiry.
5. Predict potential medicine stockouts.
6. Recommend optimal reorder quantities.
7. Classify medicines using ABC-XYZ analysis.
8. Identify inventory redistribution opportunities between branches.
9. Estimate financial losses caused by expiry and stockouts.
10. Generate actionable business recommendations through an interactive dashboard.

### 2.5 Differentiating Factors (Full Target)

Per DA-01 §12, the target is not just a collection of common features. The intended differentiators are:

1. **Integrated decision-making:** demand forecasting, batch expiry, and stockout risk combined in one decision engine.
2. **Expiry-aware replenishment:** reorder recommendations consider existing batch expiry dates.
3. **Multi-branch redistribution:** recommend transferring existing excess stock before buying new stock.
4. **Financial optimization:** estimate the financial impact of each recommendation.
5. **What-if simulation:** test demand +20%, supplier delivery 5 days late, or seasonal demand decrease.

---

## 3. Project Scope — Functional Modules (Full Target)

| ID | Module | Priority | Summary |
| --- | --- | --- | --- |
| M01 | Sales & Demand Analytics | Critical | Medicine/category sales, revenue trends, turnover |
| M02 | Seasonal Demand Forecasting | Critical | 7/30/60/90-day demand prediction, seasonality |
| M03 | Batch-Level Expiry Intelligence | Critical | Batch expiry alerts, FEFO, expected unsold quantity |
| M04 | Stockout Risk Prediction | Critical | Coverage days, risk levels, lead-time awareness |
| M05 | Inventory Reorder Optimization | Critical | ROP, safety stock, reorder quantity |
| M06 | ABC-XYZ Classification | High | Consumption value and demand variability segments |
| M07 | Multi-Branch Stock Transfer | High | Excess/shortage matching, expiry-aware transfer |
| M08 | Financial & Decision Intelligence | Critical | Losses, margins, savings estimates, recommendations |

### 3.1 First-Version Scope Boundary (User-Defined)

The first working data version is deliberately small so a beginner can understand and verify every table and calculation:

| Parameter | First version (v1) | Full target (from PDFs) |
| --- | --- | --- |
| Branches | 1 | 3–5 (DA-01), 5 (DA-02) |
| Medicine SKUs | 20 | 100–300 (DA-01), 200 (DA-02) |
| Historical period | 3 years | 2–3 years (DA-01), 3 years (DA-02) |
| Suppliers | To be defined in M02 | 15–25 |
| Data origin | **100% synthetic, explicitly labelled** | Hybrid: public + synthetic |
| Public datasets | None acquired | To be investigated and verified |
| Multi-branch transfers | Not applicable with 1 branch | Enabled with 5 branches |
| Seasonality / YoY comparison | Possible on synthetic data (3 years); not real-world evidence | Multi-year seasonal and YoY analysis |

Full target sizes are planning targets from the PDFs, **not** actual data volume. The 3-year v1 history, the daily synthetic demand table, and the schema conventions in §5.1 are **project decisions** (not PDF content); see `DECISIONS.md` D-17–D-22.

---

## 4. Stakeholders / Target Users

| User | Responsibility |
| --- | --- |
| Pharmacy Owner | Monitor financial and inventory performance |
| Inventory Manager | Manage stock, expiry, and reorder decisions |
| Procurement Manager | Plan purchases and supplier coordination |
| Branch Manager | Monitor branch-level inventory |
| Data Analyst | Analyze performance and generate insights |
| Management | Evaluate business performance and decisions |

---

## 5. Functional Requirements (Full Target)

### FR-01: Data Management
- Import medicine, sales, inventory, and purchase datasets.
- Support CSV and database-based data ingestion.
- Validate data types, missing values, and duplicate records.
- Maintain historical sales and inventory records.
- Support multiple branches and suppliers.
- Maintain provenance fields (`data_source`, `is_synthetic`, `generation_version`, `created_at`) on every dataset; the operational timestamp in `sales` is `recorded_at`, distinct from provenance `created_at` (project decision, D-20).
- Maintain a planned daily synthetic demand table (`daily_synthetic_demand`) with one row per medicine per day containing `demand_qty`, `sold_qty`, and `lost_qty`, subject to `sold_qty + lost_qty = demand_qty` (project decision, D-18; not PDF content).

### FR-02: Sales Analytics
- Analyze medicine-wise and category-wise sales.
- Calculate daily, weekly, and monthly revenue.
- Identify top-selling and slow-moving medicines.
- Analyze sales growth and demand patterns.
- Calculate inventory turnover.

### FR-03: Demand Forecasting
- Forecast future medicine demand.
- Support 7, 30, 60, and 90-day horizons.
- Compare multiple forecasting algorithms (Seasonal Naive, ETS, SARIMA, XGBoost).
- Evaluate models using MAE, RMSE, and WAPE.
- Display actual vs predicted demand.

### FR-04: Expiry Intelligence
- Track medicine batches and expiry dates.
- Identify medicines expiring within configurable periods (30/60/90 days).
- Estimate unsold quantities before expiry.
- Calculate expiry-related financial exposure.
- Recommend FEFO-based (First Expiry, First Out) stock allocation.
- Identify redistribution opportunities.

### FR-05: Stockout Prediction
- Calculate stock coverage days.
- Estimate stockout risk.
- Consider supplier lead times.
- Identify medicines with insufficient inventory.
- Generate low, medium, and high-risk classifications.

### FR-06: Reorder Optimization
- Calculate reorder points.
- Calculate safety stock.
- Recommend reorder quantities.
- Consider incoming purchase orders.
- Account for expiry exposure and expected demand.
- Provide purchase recommendations with explanations.

### FR-07: Inventory Classification
- Perform ABC analysis.
- Perform XYZ analysis.
- Generate combined ABC-XYZ segments.
- Identify critical and unpredictable inventory.

### FR-08: Branch Inventory Optimization
- Compare inventory between branches.
- Identify excess and shortage inventory.
- Recommend inter-branch transfers.
- Consider expiry dates and transfer lead time.

### FR-09: Financial Analytics
- Calculate expired inventory value.
- Estimate lost sales from stockouts.
- Calculate holding costs.
- Estimate potential savings.
- Compare traditional and optimized inventory scenarios.

### FR-10: Business Intelligence Dashboard
- Display interactive KPIs.
- Provide date, branch, category, medicine name, supplier, and risk-level filters.
- Display analytical charts.
- Show risk alerts.
- Generate downloadable reports (CSV, Excel, PDF).
- Display prioritized business recommendations with reasoning.

### 5.1 Data Conventions Added as Project Decisions (Not PDF Content)

These conventions were added by the project owner after the initial M01 draft. They extend or correct the PDFs and are tracked in `DECISIONS.md` (D-17–D-22):

1. **3-year first-version history (D-17):** 1 branch, 20 medicines, 3 years, fully synthetic.
2. **Daily synthetic demand table (D-18):** `daily_synthetic_demand` has one row per medicine per day with `demand_qty`, `sold_qty`, `lost_qty` (all non-negative integers) and `sold_qty + lost_qty = demand_qty`; every row is synthetic.
3. **Purchase dates (D-19):** `purchases` includes both `expected_date` and `received_date` to represent planned vs actual supplier delivery and lead-time variance.
4. **Operational timestamp (D-20):** `sales.recorded_at` is the operational timestamp, avoiding name collision with the provenance field `created_at`.
5. **Stock ledger conventions (D-21):** `stock_movements` includes nullable `sale_item_id`; `quantity` is signed (positive = stock increase, negative = stock decrease); `inventory_batches.remaining_qty = Σ(signed stock_movements.quantity)` for that batch, including the positive `Purchase received` movement (no separate `received_qty` term), never overwritten manually.
6. **Supplier reliability attribution (D-22):** `reliability` is from DA-01 §5, not DA-02 §3.3; the canonical DA-02 §3.5 column name is `reliability_score` (scale still to be defined in M03).

---

## 6. Non-Functional Requirements

| Requirement | Description |
| --- | --- |
| Performance | Common dashboard queries should respond efficiently |
| Reliability | Calculations should be consistent and reproducible |
| Scalability | Support additional branches, medicines, and historical data |
| Data Quality | Validate data before analytics |
| Security | Protect sensitive pharmacy and supplier information |
| Maintainability | Use modular Python code; notebooks for experimentation, `src/` for reusable logic |
| Usability | Simple and intuitive Streamlit interface |
| Reproducibility | Document datasets, configurations, and model versions |

The GitHub repository is public. No confidential, real-world pharmacy data, API keys, or credentials may be committed.

---

## 7. Out of Scope

- No medicine prescribing or dosage recommendations.
- No automated medical diagnosis.
- No direct integration with pharmacy billing systems in the initial version.
- No automatic purchase-order submission to suppliers.
- No claim of real-world savings without actual operational validation.
- This system is an inventory **decision-support** tool. It must not override medicine safety or regulatory requirements.

---

## 8. Analytical Objectives and Business KPIs (Target Specification)

Each analytical module is defined by a business question, required data, technique, and expected output. All formulas below are specifications for future implementation, not computed results.

### 8.1 Sales & Demand Analytics
- **Business questions:** top-selling and slow-moving medicines, peak months, best branch, top revenue category.
- **KPIs:** Total Revenue (sum of sales revenue), Total Units Sold, Average Daily Sales (total units / calendar days), Inventory Turnover (COGS / average inventory value), Gross Profit (Revenue − COGS), Sales Growth (current vs previous period).
- **Visuals:** daily/weekly/monthly trend, top 10 medicines, category revenue, branch comparison, slow-moving analysis.

### 8.2 Seasonal Demand Analytics
- **Questions:** seasonal demand increases, rainfall relationship, repeating monthly patterns, festival/holiday effects.
- **Techniques:** time series decomposition, month-over-month, year-over-year growth, seasonal indices, correlation analysis, lagged weather features.
- **Output:** category-wise seasonal demand insights. With 3 years of v1 data, year-over-year growth can be computed, but patterns reflect synthetic assumptions until verified on real data.

### 8.3 Batch-Level Expiry Analytics
- **KPIs:** Expiring Quantity, Expiry Exposure (financial value of at-risk stock), Expiry Loss (value of actual expired stock), Days to Expiry (expiry date − analysis date), Expected Unsold Quantity.
- **Formula:** `ExpectedUnsold = max(0, BatchStock − ExpectedAllocatedDemand)`.
- Actual allocation must consider FEFO priority, competing batches, stock availability, and remaining shelf life.

### 8.4 Stockout Analytics
- **KPIs:** Stock coverage days, number of stockout events, stockout duration, unfulfilled demand, service level / fill rate.
- **Formula:** `StockCoverageDays = AvailableStock / AverageDailyDemand`.
- If average daily demand is zero, coverage is treated as infinite/undefined — never divide by zero.
- Stockout classification target: Low, Medium, High risk within the next 7 or 14 days.
- In v1, `daily_synthetic_demand` provides `demand_qty` and `lost_qty` (unfulfilled synthetic demand), with `sold_qty + lost_qty = demand_qty` (project decision, D-18).

### 8.5 Demand Forecasting Analytics
- **Horizons:** 7 days (short-term replenishment), 30 days (monthly procurement), 60 days (medium-term planning), 90 days (seasonal/strategic planning).
- **Metrics:** `MAE = (1/n) Σ|Actual − Predicted|`, `RMSE = sqrt((1/n) Σ(Actual − Predicted)²)`, `WAPE = (Σ|Actual − Predicted| / Σ|Actual|) × 100`.
- MAPE is avoided for low-volume medicines because it can be misleading; WAPE, MAE, and scaled metrics are preferred.

### 8.6 ABC-XYZ Analysis
- **ABC:** `ACV = AnnualDemand × UnitCost`; A = high value, B = medium, C = low value.
- **XYZ:** `CV = σ / μ`; initial configurable thresholds: X `CV ≤ 0.50`, Y `0.50 < CV ≤ 1.00`, Z `CV > 1.00`.
- **Important:** these CV thresholds are initial project assumptions, not industry-wide universal rules.
- Combined categories include AX, AZ, CX, CZ, etc.; used to set monitoring priority.

### 8.7 Inventory Optimization
- `SafetyStock = z × σ_LT`, where `z` is the normal quantile for the selected service level and `σ_LT` is lead-time demand uncertainty.
- `ROP = ExpectedLeadTimeDemand + SafetyStock` (equivalently `(d × L) + SS` in DA-01).
- `RecommendedOrder = max(0, TargetStock − InventoryPosition)`.
- `InventoryPosition (IP) = AvailableStock + ConfirmedInbound − CommittedStock`.
- Expiry-aware validation: recommended quantity must be checked against expected shelf-life demand, minimum order quantity, pack size, storage capacity, and supplier constraints.
- Supplier lead-time variance uses `purchases.expected_date` vs `purchases.received_date` (project decision, D-19).
- Advanced full-target objective: minimize `(C_purchase + C_holding + C_expiry + C_stockout)` subject to service-level constraints.

### 8.8 Financial Analytics
- Metrics: Expired Inventory Cost, Near-Expiry Exposure, Lost Sales Estimate, Holding Cost, Purchase Cost, Gross Margin, Potential Savings.
- **Accounting distinction:** lost sales revenue ≠ lost profit. Stockout lost profit must use contribution margin and realistically recoverable demand.
- Potential savings must be presented as scenario-based estimates, **never** as actual realized savings.

### 8.9 Evaluation Metrics (Full Target)

| Area | Metrics |
| --- | --- |
| Demand Forecasting | MAE, RMSE, WAPE |
| Stockout Classification | Precision, Recall, F1-score, PR-AUC |
| Expiry Analysis | Expiry exposure value, projected waste quantity |
| Inventory Optimization | Stockout days, fill rate, inventory holding cost |
| Financial Impact | Expiry loss reduction, estimated savings |

Baseline vs proposed experiment (later): Scenario A = traditional inventory ordering; Scenario B = forecast-based ordering + expiry-aware optimization, simulated on the same historical demand and supply conditions.

---

## 9. Predictive Analytics Design (Target Specification)

| Model / Engine | Input | Output | Approach |
| --- | --- | --- | --- |
| Model 01 — Demand Forecasting | Historical sales, lag features (7/14/30 days), rolling averages, calendar/seasonal indicators, weather where useful | 7/30/60/90-day demand | Seasonal Naive (baseline), ETS, SARIMA, XGBoost |
| Model 02 — Stockout Risk Prediction | Current stock, predicted demand, average daily sales, supplier lead time, safety stock, historical stockout frequency, seasonal change | Stockout probability + Low/Medium/High | Logistic Regression, Random Forest, XGBoost |
| Model 03 — Expiry Risk Intelligence | Batch quantity, expiry date, FEFO allocation, predicted demand | Expected unsold quantity, expiry exposure | Forecast-driven batch simulation, rule-based first (no unnecessary ML) |
| Engine 04 — Inventory Optimization | Forecasts, batch stock, supplier constraints, cost parameters | Reorder quantities, transfer recommendations | Inventory simulation, SciPy optimization, constrained decision rules |

**Model development rules (mandatory):**
1. Chronological train-test split only.
2. Rolling-origin backtesting.
3. Avoid future information leakage.
4. Compare every advanced model against a simple baseline.
5. Analyze performance by medicine category.
6. For imbalanced stockout data, use Precision, Recall, F1, and PR-AUC.
7. Show explainable reasons for every recommendation.

**Synthetic-label warning:** models trained on synthetic stockout labels and synthetic expiry events learn synthetic assumptions. Results must never be presented as equivalent to real pharmacy deployment performance.

---

## 10. Dashboard and Reporting Specification (Full Target)

- **Technology:** Python + Streamlit (recommended in both PDFs).
- **Page blueprint:** 11 page files listed in DA-02 Part 7 (`01_Overview.py` through `11_Action_Center.py`); DA-02 §6.1 says "10 pages" while listing 11 items, and DA-01 §7 lists 10 differently named pages. The 11-file DA-02 tree is the chosen target; see `DECISIONS.md`.
- **Executive KPIs:** Total Inventory Value, Expiry Exposure, Stockout Risks, Potential Savings — values intentionally blank until real calculations exist.
- **Global filters:** date range, branch, category, medicine name, supplier, risk level.
- **Interactions:** select medicine → forecast; select batch → expiry timeline; compare branches; download filtered reports; view recommendation explanations; run what-if scenarios.
- **Export formats:** CSV (analytical data), Excel (operational reports), PDF (management summary).
- **Reports:** Expiry Risk, Stockout Risk, Monthly Sales, Demand Forecast, Reorder Recommendation, Branch Transfer, Financial Impact.
- **Action Center:** prioritized recommendations with reasoning, e.g. "High risk because current stock covers only 4 days of expected demand while supplier lead time is 7 days." Illustrative example from DA-01 §7 — **not a model result**.

---

## 11. Acceptance Criteria and Project Rules

Milestone 1 acceptance criterion (DA-02 Part 8): **approved SRS, architecture, and requirements.**

Five rules from DA-02 §9 that must never be compromised:

1. No fake real-world business results.
2. No random train-test splitting for time-series forecasting.
3. No expiry prediction without batch-level data.
4. No reorder recommendation without supplier lead time and incoming stock.
5. No ML model without comparison against a simple baseline.

---

## 12. References

- `docs/DA - 01.pdf` — Pharmacy Expiry & Stockout Intelligence System: concept, 8 features, 6 layers, 7-milestone roadmap, evaluation, tech stack, folder structure, differentiation, boundary.
- `docs/DA - 02.pdf` — Complete Project SRS & Development Blueprint: finalized scope, FR-01–FR-10, NFR, dataset strategy, PostgreSQL schema foundation, KPI formulas, ML design, dashboard spec, 10-milestone plan, risk management, portfolio deliverables.
