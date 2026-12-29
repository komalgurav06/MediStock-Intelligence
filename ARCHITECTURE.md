# Architecture

**Project:** MediStock Intelligence  
**Document status:** Milestone 1 blueprint — no application code, schema file, database, or dataset has been created yet.  
**Source documents:** `docs/DA - 01.pdf` (§4, §9, §10), `docs/DA - 02.pdf` (Part 2, Part 3, Part 5, Part 6, Part 7, Part 9, Part 11)

---

## 1. Architectural Intent

MediStock Intelligence is designed as a modular, local-first Python + SQL analytics system that moves from descriptive analytics to predictive analytics to prescriptive decision support. The guiding rule from DA-02 Part 11 is to build a strong foundation first (requirements, data, database, EDA) before adding ML models or a dashboard.

For the **first working data version**, the system is intentionally small: 1 branch, 20 medicines, 3 years of data, **100% synthetic and clearly labelled**. The architecture below describes the **full target** while marking what is deferred.

---

## 2. Six Analytical Layers (DA-01 §4)

```
1. Data Collection Layer
   Sales · Inventory · Batch Details · Purchase · Suppliers · Calendar · Weather
        ↓
2. Data Cleaning & Processing
   Pandas · NumPy · Missing Values · Duplicates · Data Validation · Feature Engineering
        ↓
3. Exploratory & Statistical Analysis
   EDA · Trend Analysis · Seasonality · ABC-XYZ · Correlation · Financial Analysis
        ↓
4. Predictive Analytics Layer
   Demand Forecasting · Stockout Prediction · Expiry Risk Estimation
        ↓
5. Prescriptive Analytics Layer
   Reorder Optimization · Safety Stock · FEFO · Inventory Transfer · Cost Optimization
        ↓
6. Business Intelligence Dashboard
   KPIs · Interactive Charts · Risk Alerts · Forecasts · Recommendations · Reports
```

---

## 3. Conceptual Data Flow (DA-02 §3.2)

```
MASTER TABLES                 TRANSACTION TABLES                    ANALYTICAL OUTPUTS
categories                    sales / sale_items                    daily_demand_features
medicines        ──────────▶  inventory_batches           ───────▶  demand_forecasts
branches                      purchases / purchase_items            stockout_predictions
suppliers                     stock_movements                       expiry_risk_assessments
medicine_suppliers            transfers / transfer_items            reorder_recommendations
                              daily_synthetic_demand (planned,      inventory_simulations
                                synthetic v1: demand/sold/lost)     model_evaluations
                                                                    weather_data, holiday_calendar
                                                                      ↓
                                       Streamlit Business Intelligence Dashboard
                                       (10 analytical + 1 Action Center page files)
```

Actual relationships are enforced through the SQL schema (Section 5), not by this conceptual diagram.

---

## 4. Technology Stack (DA-02 Part 9 / DA-01 §9)

| Layer | Technology | Notes |
| --- | --- | --- |
| Programming | Python | Beginner-friendly, primary language |
| Data processing | Pandas, NumPy | Core learning focus |
| Database | PostgreSQL | Relational DB with foreign keys and constraints; CSV + Pandas acceptable in early stages |
| SQL analysis | SQL | Aggregations, window functions, time-based queries |
| Visualization | Plotly, Matplotlib, Seaborn | Matplotlib/Seaborn also part of current learning |
| Statistics / Time series | SciPy, Statsmodels | ETS, SARIMA, decomposition |
| Machine Learning | Scikit-learn, XGBoost | Logistic Regression, Random Forest, XGBoost |
| Optimization | SciPy Optimize | Constrained reorder and cost decisions |
| Dashboard | Streamlit | 11-page blueprint (see Section 8) |
| Testing | Pytest | Planned for later milestones |
| Notebook environment | JupyterLab | Experimentation only |
| Version control | Git + GitHub | Public repository |

**Explicit non-choice:** React, Laravel, MERN, and Power BI are **not** part of the plan for this stage; the primary focus is Data Analytics in Python + SQL + Streamlit.

The existing `requirements.txt` already pins the intended packages (including pandas, numpy, scipy, statsmodels, scikit-learn, xgboost, streamlit, plotly, matplotlib, seaborn, psycopg2-binary, SQLAlchemy, Faker, pytest, jupyterlab) and is left unchanged in Milestone 1.

---

## 5. Database Design (Target Specification)

### 5.1 Relational Model

13 primary tables plus analytical output tables (DA-02 §3.3):

| Table | Important columns | Group |
| --- | --- | --- |
| `categories` | category_id, category_name | Master |
| `medicines` | medicine_id, name, category_id, unit, price, cost | Master |
| `branches` | branch_id, branch_name, location | Master |
| `suppliers` | supplier_id, supplier_name, lead_time_days, reliability_score (DA-02 §3.5; `reliability` is DA-01 §5 only) | Master |
| `medicine_suppliers` | medicine_id, supplier_id, purchase_price | Master / junction |
| `sales` | sale_id, sale_date, branch_id, recorded_at (project decision D-20) | Transaction |
| `sale_items` | sale_item_id, sale_id, medicine_id, quantity, unit_price | Transaction |
| `inventory_batches` | batch_id, medicine_id, branch_id, expiry_date, remaining_qty (calculated from movements) | Inventory |
| `purchases` | purchase_id, supplier_id, branch_id, order_date, status, expected_date, received_date (D-19) | Transaction |
| `purchase_items` | purchase_item_id, purchase_id, medicine_id, quantity | Transaction |
| `stock_movements` | movement_id, batch_id, movement_type, quantity (signed), date, sale_item_id (nullable) (D-21) | Inventory |
| `transfers` | transfer_id, source_branch, destination_branch, status | Transfer |
| `transfer_items` | transfer_item_id, transfer_id, batch_id, quantity | Transfer |

**Planned synthetic table (project decision D-18, not PDF content):** `daily_synthetic_demand` — one row per medicine per day with `demand_qty`, `sold_qty`, `lost_qty` and `sold_qty + lost_qty = demand_qty`; all rows synthetic.

Analytical / external tables: `daily_demand_features`, `demand_forecasts`, `stockout_predictions`, `expiry_risk_assessments`, `reorder_recommendations`, `inventory_simulations`, `weather_data`, `holiday_calendar`, `model_evaluations`.

> The exact column-level definitions of the **initial executable foundation** are documented in `DATA_DICTIONARY.md` (from DA-02 §3.5), together with the project-decision extensions (D-18–D-21). No `.sql` file is created in Milestone 1.

### 5.2 Core Relationships (DA-02 §3.4)

- One category → Many medicines
- One medicine → Many sales items
- One medicine → Many inventory batches
- One branch → Many inventory batches
- One supplier → Many purchases
- One purchase → Many purchase items
- One batch → Many stock movements
- One transfer → Many transfer items
- One medicine → Multiple suppliers

### 5.3 Foundation Constraints and Indexes (DA-02 §3.5, specification only)

The initial PostgreSQL foundation covers `categories`, `medicines`, `branches`, `suppliers`, `sales`, `sale_items`, `inventory_batches`, plus four indexes: `idx_sales_date`, `idx_sale_items_medicine`, `idx_batches_expiry`, `idx_batches_branch_medicine`. Key constraints include `UNIQUE` on category name and `(branch_id, medicine_id, batch_code)`, `CHECK (quantity > 0)` on sale items, `CHECK (expiry_date > received_date)`, and the `remaining_qty` invariants `>= 0` and `<= received_qty`.

`sales` and `sale_items` are separate so one transaction can contain multiple medicines. Batch consumption is connected through a batch allocation / stock movement mechanism so batch-wise expiry analysis and FEFO simulation are accurate.

**Project-decision adjustments (not PDF content):** `sales.created_at` is renamed to `sales.recorded_at` so it does not clash with the provenance field `created_at` (D-20); `remaining_qty` is a calculated value from `stock_movements` rather than a manually maintained column (D-21).

### 5.4 Event-Based Inventory Accounting (DA-02 §3.6)

**Critical decision:** stock is never manually overwritten. It is derived from event-based `stock_movements`.

| Movement type | Signed `quantity` | Effect on stock |
| --- | --- | --- |
| Purchase received | Positive (`+`) | Increase (credits `received_qty` once) |
| Sale allocation | Negative (`−`) | Decrease |
| Customer return | Positive (`+`) | Increase (after eligibility check) |
| Expiry write-off | Negative (`−`) | Decrease |
| Branch transfer out | Negative (`−`) | Decrease |
| Branch transfer in | Positive (`+`) | Increase |
| Stock adjustment | Positive or negative (`+` / `−`) | Increase / decrease with reason |

**Quantity sign rule and derived stock (project decision D-21, not PDF content):**
- `stock_movements.quantity` is signed and non-zero: `quantity > 0` increases batch stock, `quantity < 0` decreases batch stock.
- `stock_movements.sale_item_id` is **nullable** (`REFERENCES sale_items(sale_item_id)`): populated for `Sale allocation` movements to link a batch deduction to the exact sale line, `NULL` for all other movement types.
- `inventory_batches.remaining_qty` is **calculated from movements**, never stored/updated by hand: `remaining_qty = Σ(quantity of all stock_movements for that batch)`, **including** the positive `Purchase received` movement. Do not add `received_qty` again — that movement already credits it, so adding it separately would double-count stock. The invariants `0 <= remaining_qty <= received_qty` must hold after applying the ledger.

- Every sale is allocated to specific batches using **FEFO (First Expiry, First Out)**: the earliest-expiring eligible batch is consumed first.
- Expired, recalled, damaged, or quarantined inventory is excluded from sellable stock.
- **Inventory Position:** `IP = AvailableStock + ConfirmedInbound − CommittedStock`.
- Reorder recommendations use `IP`, not raw shelf stock.

---

## 6. Data Governance and Provenance

- All v1 data is **synthetic** and generated by business rules — never claim it is real pharmacy data.
- Every dataset carries `data_source`, `is_synthetic`, `generation_version`, and `created_at` (DA-02 §2.5). The operational `sales.recorded_at` is a separate column and must not be confused with provenance `created_at` (D-20).
- In v1: `data_source = 'synthetic'` and `is_synthetic = TRUE` on every record.
- Public datasets are not yet acquired; their sources, licenses, and date ranges remain unverified. See `DATASET_SOURCES.md`.
- Synthetic seasonality rules (e.g. summer or monsoon demand shifts, weekday/weekend differences, supplier delays, overstock → expiry exposure) are **assumptions**, not medical facts. They must be verified against actual sales data when available.

---

## 7. Analytical and Decision Engine Design

### 7.1 Shared Calculation Contract

| Concern | Rule |
| --- | --- |
| Stock coverage | `AvailableStock / AverageDailyDemand`; if demand = 0 → infinite/undefined, never divide by zero |
| Reorder point | `ROP = ExpectedLeadTimeDemand + SafetyStock` |
| Safety stock | `z × σ_LT` for chosen service level |
| Reorder quantity | `max(0, TargetStock − InventoryPosition)` |
| Expected unsold | `max(0, BatchStock − ExpectedAllocatedDemand)` under FEFO |
| ABC | `ACV = AnnualDemand × UnitCost` |
| XYZ | `CV = σ / μ`; X ≤ 0.50, Y (0.50, 1.00], Z > 1.00 (configurable assumptions) |
| Forecast error | MAE, RMSE, WAPE (avoid MAPE on low-volume items) |
| Lost sales vs profit | Lost sales revenue ≠ lost profit; use contribution margin and recoverable demand |
| Savings | Scenario-based estimates only, never claimed as realized real-world savings |
| Daily demand reconciliation (v1 synthetic, D-18) | `sold_qty + lost_qty = demand_qty` per medicine per day; all non-negative; `lost_qty` = synthetic unfulfilled demand |
| Batch remaining stock (D-21) | `Σ(signed stock_movements.quantity)` for that batch, including `Purchase received` (no separate `received_qty` term); invariant `0 <= remaining_qty <= received_qty` |
| Supplier delivery variance (D-19) | `purchases.received_date − purchases.expected_date` (planned vs actual lead time) |

### 7.2 Model Pipeline (Full Target)

1. **Ingestion & validation** → typed tables, missing values, duplicates, referential integrity, provenance fields.
2. **Feature engineering** → lag features (7/14/30 days), rolling averages, month/week/day-of-week, seasonal and holiday indicators, weather where available.
3. **Forecasting (Model 01)** → Seasonal Naive baseline, ETS, SARIMA, XGBoost; horizons 7/30/60/90 days.
4. **Stockout risk (Model 02)** → Logistic Regression, Random Forest, XGBoost; Low/Medium/High risk; Precision, Recall, F1, PR-AUC.
5. **Expiry intelligence (Model 03)** → rule-based FEFO batch simulation first, no unnecessary ML.
6. **Optimization (Engine 04)** → safety stock, ROP, reorder quantity, expiry-aware validation, inter-branch transfer, what-if scenarios.
7. **Evaluation** → chronological split, rolling-origin backtesting, baseline comparison, category-level error analysis, explainable reasons.

Data leakage rule: **no random train-test split** for time-series forecasting; future data must never enter training.

---

## 8. Dashboard and Reporting Architecture (Full Target)

- **Framework:** Streamlit, `dashboard/app.py` plus `dashboard/pages/`, `components/`, `charts/`, `utils/`.
- **Page blueprint:** 11 page files from DA-02 Part 7:
  `01_Overview.py`, `02_Sales_Analytics.py`, `03_Seasonal_Analysis.py`, `04_Demand_Forecasting.py`, `05_Expiry_Intelligence.py`, `06_Stockout_Monitor.py`, `07_Inventory_Optimization.py`, `08_ABC_XYZ_Analysis.py`, `09_Branch_Intelligence.py`, `10_Financial_Analytics.py`, `11_Action_Center.py`.
  *(DA-02 §6.1 says "10 pages" while listing 11; see `DECISIONS.md` D-06.)*
- **Rule:** dashboard imports reusable business logic from `src/`, never directly from notebooks.
- **Performance strategy:** SQL aggregation, caching, and precomputed analytical outputs.
- **Exports:** CSV, Excel, PDF; 7 named reports (Expiry Risk, Stockout Risk, Monthly Sales, Demand Forecast, Reorder Recommendation, Branch Transfer, Financial Impact).

---

## 9. Target Folder Structure

DA-02 Part 7 target layout (full project):

```
MediStock-Intelligence/
├── README.md, SRS.md, ARCHITECTURE.md, DATASET_SOURCES.md,
│   DATA_DICTIONARY.md, IMPLEMENTATION_STATUS.md, DECISIONS.md,
│   requirements.txt, .env.example, .gitignore
├── config/          (settings.yaml, model_config.yaml, inventory_rules.yaml)
├── data/            (raw/public, raw/synthetic, interim, processed, external, README.md)
├── database/        (schema/, queries/, seeds/, migrations/)
├── notebooks/       (12 numbered notebooks, 01_Data_Collection … 12_Financial_Impact)
├── src/             (data_ingestion, data_validation, data_processing,
│                     feature_engineering, analytics, forecasting,
│                     stockout_prediction, expiry_intelligence,
│                     inventory_optimization, simulation, evaluation,
│                     database, reporting)
├── models/          (forecasting/, stockout/, evaluation/)
├── dashboard/       (app.py, pages/ (11 files), components/, charts/, utils/)
├── reports/         (business_insights/, model_evaluation/,
│                     visualizations/, generated_reports/)
├── tests/           (test_data_validation.py, test_forecasting.py,
│                     test_expiry.py, test_stockout.py,
│                     test_inventory.py, test_database.py)
└── docs/            (diagrams/, screenshots/, methodology/, user_guide/)
```

**Current repository state (Milestone 1):** only the root documentation pack listed above plus `requirements.txt`, `.gitignore`, and the two PDFs in `docs/`. All other folders are **planned**, not created.

---

## 10. Development Dependency Flow (DA-02 Part 11)

1. **Foundation:** SRS, Architecture, Requirements, GitHub setup ← *current milestone*
2. **Data:** Public source investigation, synthetic generator, data dictionary
3. **Database:** PostgreSQL, SQL, ETL, validation
4. **Analytics:** EDA, statistics, business insights
5. **Intelligence:** Forecasting, stockout, expiry models
6. **Optimization:** Reorder, FEFO, transfers, financial simulation
7. **Presentation:** Streamlit dashboard, reports, documentation

The PDFs' strategic advice: make M01–M04 exceptionally strong first; a weak dataset and analytical foundation cannot be rescued by advanced ML models or dashboards.
