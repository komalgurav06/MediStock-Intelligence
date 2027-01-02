# Decisions Log

**Project:** MediStock Intelligence  
**Document status:** Milestone 1 decision record  
**Sources:** `docs/DA - 01.pdf`, `docs/DA - 02.pdf`, explicit user instructions for Milestone 1, and the user-directed Milestone 1 documentation update (project decisions D-17–D-22, **not PDF content**)

Each decision records **what** was decided, **why**, **where it came from**, and **what it affects**. Decisions D-01–D-16 are grounded in the PDFs or earlier user choices; decisions D-17–D-22 are **project decisions that extend or correct the PDFs and must not be cited as PDF content**. "Open" items are flagged for a later milestone; nothing in this file is a computed result.

---

## 1. Decision Log

### D-01 — Full Advanced System as the Later Target
- **Decision:** Keep the complete 8-module scope from the PDFs as the long-term target (Sales & Demand Analytics, Seasonal Demand Forecasting, Batch-Level Expiry Intelligence, Stockout Risk Prediction, Inventory Reorder Optimization, ABC-XYZ Classification, Multi-Branch Stock Transfer, Financial & Decision Intelligence).
- **Reason:** Finalized scope in DA-01 §15 and DA-02 Part 1.
- **Impact:** Documented in full in `SRS.md` and `ARCHITECTURE.md`; built incrementally, not all at once.

### D-02 — Milestone 1 Is Documentation Only
- **Decision:** Create only the 7 root documentation files in this milestone. Write no application code, notebooks, SQL files, or data files.
- **Reason:** Explicit user instruction; matches DA-02 page 26–27 ("Let's begin: Milestone 1 – Project Foundation", root documentation pack first).
- **Impact:** Repository contains docs only; `requirements.txt` and `.gitignore` untouched; no commits or pushes.

### D-03 — First Version Scope: 1 Branch, 20 Medicines, 3 Years, Fully Synthetic (Updated by D-17)
- **Decision:** The first working data version uses 1 branch, 20 medicine SKUs, **3 years** of history, and **100% synthetic data** labelled on every record. Full PDF targets (3 years, 200 SKUs, 5 branches, 15–25 suppliers, hybrid data) remain the later goal.
- **Reason:** Explicit user instruction (beginner-friendly first version) plus user answer choosing fully synthetic now; history changed from 1 year to 3 years by project decision D-17.
- **Impact:** `SRS.md` §3.1, `DATASET_SOURCES.md` §3 and §6, `IMPLEMENTATION_STATUS.md`. With 1 branch, multi-branch transfer is not applicable; with 3 years, year-over-year analysis can be computed on synthetic data, but it is not real-world evidence.

### D-04 — No Invented Sources, Licenses, or Results
- **Decision:** Log Kaggle, UCI, Open-Meteo, data.gov.in, and NCDC strictly as *unverified candidates to investigate*. Do not claim a specific dataset, license, date range, schema, or result for any of them. Do not claim any KPI, forecast accuracy, expiry loss, or savings.
- **Reason:** Explicit user instruction and DA-02 §2.2 dataset rule ("generic retail dataset does not automatically become a pharmacy dataset").
- **Impact:** `DATASET_SOURCES.md` §1, §4, §8; `IMPLEMENTATION_STATUS.md` §6.

### D-05 — Track Both Milestone Roadmaps
- **Decision:** Use DA-02's 10-milestone plan (M01–M10) as the primary tracker and include a full cross-reference to DA-01's 7-milestone plan.
- **Reason:** User chose "Document both mappings" when asked about the contradiction between DA-01 §11 (7 milestones; M1 includes data collection) and DA-02 Part 8 (10 milestones; M01 = foundation, M02 = data).
- **Impact:** `IMPLEMENTATION_STATUS.md` §2 and §3.

### D-06 — Dashboard Target: 11 Page Files from DA-02
- **Decision:** Record the 11 page files in DA-02 Part 7 (`01_Overview.py` … `11_Action_Center.py`) as the dashboard blueprint, and explicitly flag the "10 pages" text in DA-02 §6.1 plus DA-01's different 10-page list.
- **Reason:** User chose the 11-file tree while acknowledging the count discrepancy.
- **Impact:** `ARCHITECTURE.md` §8, `SRS.md` §10, `IMPLEMENTATION_STATUS.md` deliverable 10.

### D-07 — PostgreSQL for Full Target; CSV + Pandas Acceptable Early
- **Decision:** Target PostgreSQL as the integrated relational database; CSV + Pandas is acceptable during early development. No database file or schema is created in M01.
- **Reason:** DA-02 §3.1 — multiple related entities, foreign keys, complex analytical SQL, window functions, time-based analysis, data integrity.
- **Impact:** `ARCHITECTURE.md` §4 and §5; `DATA_DICTIONARY.md` §2.

### D-08 — Event-Based Stock Ledger, FEFO, and Inventory Position
- **Decision:** Never overwrite stock manually. Derive stock from `stock_movements` events; allocate every sale to batches using FEFO (earliest-expiring eligible batch first); exclude expired/recalled/damaged/quarantined stock; use `IP = AvailableStock + ConfirmedInbound − CommittedStock` for reorder decisions.
- **Reason:** DA-02 §3.6; required for accurate batch-level expiry and FEFO simulation.
- **Impact:** `ARCHITECTURE.md` §5.4, `DATA_DICTIONARY.md` §3, `SRS.md` §8.7.

### D-09 — Chronological Validation and Baseline Comparison
- **Decision:** Use chronological train/test splits and rolling-origin backtesting; never random-split time series; never add an ML model without comparing it to a simple baseline; analyze errors by category.
- **Reason:** DA-01 §6, DA-02 Part 5 and §9 ("five rules we should never compromise").
- **Impact:** `SRS.md` §9, `ARCHITECTURE.md` §7.2.

### D-10 — Rule-Based Expiry Simulation Before ML
- **Decision:** Implement expiry risk as forecast-driven batch simulation/FEFO first; do not force an ML algorithm where it is not needed. No expiry prediction without batch-level data.
- **Reason:** DA-01 §7 Model C, DA-02 Part 5 Model 03, DA-02 §9 rule 3.
- **Impact:** `SRS.md` §9, `ARCHITECTURE.md` §7.2.

### D-11 — ABC-XYZ Thresholds Are Configurable Assumptions
- **Decision:** Use X `CV ≤ 0.50`, Y `0.50 < CV ≤ 1.00`, Z `CV > 1.00` as initial configurable thresholds, documented as project assumptions rather than universal industry rules.
- **Reason:** DA-02 §4.6 explicitly states these are initial project assumptions.
- **Impact:** `SRS.md` §8.6, `DATA_DICTIONARY.md` §5, `ARCHITECTURE.md` §7.1.

### D-12 — Decision-Support Boundary and No Fake Savings
- **Decision:** The system is an inventory decision-support tool only — no prescribing, dosage, or diagnosis; no override of medicine safety or regulatory requirements; no claims of real-world savings without operational validation. Potential savings are scenario-based estimates only.
- **Reason:** DA-01 §12, DA-02 §1.7, §4.8, §9 rule 1.
- **Impact:** `SRS.md` §7, §8.8; `ARCHITECTURE.md` §7.1.

### D-13 — Provenance Fields on Every Dataset
- **Decision:** Maintain `data_source`, `is_synthetic`, `generation_version`, `created_at` on every dataset, including analytical outputs; `sales.recorded_at` is a separate operational timestamp (D-20).
- **Reason:** DA-02 §2.5; ensures synthetic data is never mistaken for real collected data.
- **Impact:** `DATASET_SOURCES.md` §3, `DATA_DICTIONARY.md` §1.

### D-14 — DA-02 SQL Foundation Is Canonical Where PDFs Disagree
- **Decision:** Where DA-01 §5's conceptual table list and DA-02 §3.3/§3.5's schema use different names or structures, follow DA-02 §3.5 (e.g. `selling_price`/`purchase_cost` instead of `unit_price`; `sales` + `sale_items` instead of one `Sales` table; `inventory_batches` + `stock_movements` instead of `Inventory.current_stock`; `lead_time_days` instead of `lead_time`).
- **Reason:** DA-02 §3.5 is the only executable schema foundation in the PDFs and supports multi-item transactions and batch-level accounting.
- **Impact:** `DATA_DICTIONARY.md` §6; no code or schema needs to be changed because none exists yet.

### D-15 — Python + SQL + Streamlit Stack, No Frontend/BI Diversion
- **Decision:** Build with Python, Pandas/NumPy, SQL/PostgreSQL, Statsmodels/Scikit-learn/XGBoost, SciPy, Matplotlib/Seaborn/Plotly, and Streamlit. Do not add React, Laravel, MERN, or Power BI at this stage.
- **Reason:** DA-01 §9 explicitly recommends against adding those now so the project stays Data Analytics focused and matches the user's Python/Pandas/SQL learning.
- **Impact:** `ARCHITECTURE.md` §4.

### D-16 — Public Repository Hygiene
- **Decision:** Never commit confidential pharmacy/supplier data, API keys, or credentials. `docs/*.pdf` is already ignored by `.gitignore`, so the two reference PDFs stay local. `requirements.txt` and `.gitignore` are unchanged in M01.
- **Reason:** Repository is public; user asked not to modify those two files.
- **Impact:** `README.md`, `ARCHITECTURE.md` §6.

---

## 1B. Project Decisions Added in the Milestone 1 Documentation Update (NOT PDF Content)

These six decisions come from the project owner's update instruction, not from `DA - 01.pdf` or `DA - 02.pdf`. They extend or correct the PDF blueprint and apply to documentation only (no code, data, commit, or push).

### D-17 — First Version History Changed to 3 Years
- **Decision:** Change the first version history from 1 year to **3 years**, keeping 1 branch, 20 medicines, and fully synthetic data.
- **Origin:** User instruction — **project decision, not PDF content**. Supersedes the 1-year value in D-03.
- **Reason:** Gives multi-year synthetic history for seasonal and year-over-year analysis while keeping the SKU/branch count small for a beginner.
- **Impact:** Updated in `SRS.md`, `ARCHITECTURE.md`, `DATASET_SOURCES.md`, `DATA_DICTIONARY.md`, `IMPLEMENTATION_STATUS.md`, `README.md`, and D-03 above.

### D-18 — Planned Daily Synthetic Demand Table
- **Decision:** Add a planned daily table `daily_synthetic_demand` with one row per medicine per day containing `demand_qty`, `sold_qty`, and `lost_qty` (all non-negative synthetic integers), subject to **`sold_qty + lost_qty = demand_qty`**. Every row is synthetic with provenance fields (`is_synthetic = TRUE`, `data_source = 'synthetic'`).
- **Origin:** User instruction — **project decision, not PDF content**.
- **Reason:** Makes synthetic demand, fulfilled sales, and unfulfilled (lost) demand explicitly reconcilable for stockout and lost-sales analysis.
- **Impact:** Specified in `DATA_DICTIONARY.md` §3.1, `ARCHITECTURE.md` §3/§5.1/§7.1, `DATASET_SOURCES.md` §3/§7, `SRS.md` FR-01/§5.1/§8.4, `IMPLEMENTATION_STATUS.md` §4.

### D-19 — `expected_date` and `received_date` on `purchases`
- **Decision:** Include both `expected_date` (planned delivery) and `received_date` (actual delivery) on `purchases` so planned vs actual supplier lead time can be represented.
- **Origin:** User instruction — **project decision, not PDF content**.
- **Reason:** Supports supplier-delay realism and lead-time variance analysis for reorder and stockout logic.
- **Impact:** `DATA_DICTIONARY.md` §3, `ARCHITECTURE.md` §5.1/§7.1, `DATASET_SOURCES.md` §3/§7, `SRS.md` §5.1/§8.7, `IMPLEMENTATION_STATUS.md` §4.

### D-20 — Rename Operational Timestamp in `sales` to `recorded_at`
- **Decision:** Replace `sales.created_at` (from DA-02 §3.5) with `sales.recorded_at` as the operational sale timestamp. Provenance `created_at` stays reserved for record-generation metadata.
- **Origin:** User instruction — **project decision, not PDF content**.
- **Reason:** Avoids column-name collision between the operational timestamp and the provenance field `created_at` on every dataset.
- **Impact:** `DATA_DICTIONARY.md` §1/§2.5, `ARCHITECTURE.md` §5.1/§5.3/§6, `SRS.md` FR-01/§5.1, `IMPLEMENTATION_STATUS.md` §4.

### D-21 — `stock_movements` Link, Signed Quantity Rule, and Derived `remaining_qty`
- **Decision:** Add nullable `sale_item_id` (`REFERENCES sale_items(sale_item_id)`) to `stock_movements` (populated for `Sale allocation`, `NULL` otherwise). Define `quantity` as a signed non-zero integer: positive = stock increase, negative = stock decrease. Define `inventory_batches.remaining_qty` as **calculated from movements** — `Σ(signed movement quantity for the batch)`, **including** the positive `Purchase received` movement (do not add `received_qty` again, as that would double-count stock) — never manually overwritten, with invariants `0 <= remaining_qty <= received_qty`.
- **Origin:** User instruction — **project decision, not PDF content**. Refines D-08.
- **Reason:** Guarantees an auditable event ledger, traces every batch deduction to its sale line, and keeps batch stock consistent with FEFO movements.
- **Impact:** `DATA_DICTIONARY.md` §2.7/§3/§3.2/§5, `ARCHITECTURE.md` §5.1/§5.3/§5.4/§7.1, `SRS.md` §5.1, `IMPLEMENTATION_STATUS.md` §4.

### D-22 — Correct Attribution of `reliability`
- **Decision:** `reliability` belongs to **DA-01 §5 only**, not DA-02 §3.3. The canonical column name remains `reliability_score` from DA-02 §3.5; its numeric scale is still undefined and to be decided in M03.
- **Origin:** User-directed correction to the discrepancy register — **project decision, not PDF content**.
- **Reason:** Fixes discrepancy #6, which had incorrectly attributed `reliability` to DA-02 §3.3.
- **Impact:** `DECISIONS.md` discrepancy #6, `DATA_DICTIONARY.md` §6, `ARCHITECTURE.md` §5.1, `SRS.md` §5.1.

### D-23 — Synthetic Daily Demand Pattern Assumptions (Step 2, NOT Medical Facts)
- **Decision:** Generate `data/raw/synthetic/daily_synthetic_demand.csv` for 1 branch × 20 medicines × every day from 2023-01-01 to 2025-12-31 (1096 days, 21,920 rows) with `demand_qty` only. `sold_qty` and `lost_qty` are intentionally not generated now (they will come later from stock simulation). Uses a fixed-seed NumPy generator (`numpy.random.default_rng`, seed = 42) and Poisson-based daily demand.
- **Origin:** User instruction for Milestone 2 step 2 (improved) — **project decision / synthetic assumption block, not PDF content and not medical fact**.
- **Assumptions (all synthetic, illustrative only):**
  - Base daily demand per medicine (units/day, before weekday/season/profile effects): med 1=22, 2=16, 3=6, 4=12, 5=5, 6=18, 7=4, 8=10, 9=7, 10=20, 11=5, 12=8, 13=7, 14=2, 15=9, 16=12, 17=4, 18=15, 19=3, 20=14.
  - Weekday factor = 1.00 (Mon–Fri); weekend factor = 0.85 (Sat–Sun).
  - Seasonal multipliers by category (month-based): Analgesic (cat 1) ×1.10 in Dec–Feb; Antihistamine (cat 2) ×1.10 in Dec–Feb; Antipyretic (cat 5) ×1.15 in Dec–Feb and ×1.05 in Jul–Sep; Bronchodilator (cat 7) ×1.15 in Dec–Feb; Electrolyte (cat 8) ×1.20 in Mar–Jun; Oral Rehydration (cat 10) ×1.25 in Mar–Jun; Antacid/Antibiotic/Antiseptic/Multivitamin have no seasonal rule (factor 1.0).
  - Variability profiles (for XYZ/forecasting variety): **stable (12 meds, target X)** = med 1,2,4,6,8,10,12,13,15,16,18,20 use Poisson(expected_mean); **moderate (5 meds, target Y)** = med 3,5,7,9,11 use gamma-Poisson overdispersion (`MODERATE_GAMMA_SHAPE = 3.0`); **intermittent (3 meds, target Z)** = med 14,17,19 use many zero days with occasional spikes (`INTERMITTENT_ACTIVE_PROB = 0.30`, `INTERMITTENT_SPIKE_MULTIPLIER = 2.2`, Poisson spike when active).
  - Expected mean before profile draw: `expected_mean = base_demand × weekday_or_weekend_factor × seasonal_factor`; `demand_qty` is a non-negative integer count from the profile generator.
- **Reason:** Makes demand realistic enough for XYZ classification and forecasting (stable/moderate/intermittent mix) while staying simple, explainable, and reproducible; patterns are assumptions to be replaced/validated against real data later.
- **Impact:** `src/data_ingestion/generate_daily_synthetic_demand.py`, `data/raw/synthetic/daily_synthetic_demand.csv`, and this decision record. `sold_qty`/`lost_qty` remain pending stock simulation.

### D-24 — Synthetic Stock Simulation Assumptions (Step 3, NOT Medical Facts)
- **Decision:** Add a day-by-day stock simulation over 2023-01-01 to 2025-12-31 that reads the fixed Step 2 `daily_synthetic_demand.demand_qty` and creates `purchases.csv`, `purchase_items.csv`, `inventory_batches.csv`, `sales.csv`, `sale_items.csv`, `stock_movements.csv`, and fills `sold_qty`/`lost_qty` in `daily_synthetic_demand.csv`. Uses fixed-seed NumPy (`default_rng(42)`) plus `random.Random(42)` for ordering/short-dated flags; all rows synthetic with provenance fields.
- **Origin:** User instruction for Milestone 2 step 3 (with three explicit changes) — **project decision / synthetic assumption block, not PDF content and not medical fact**. Refines D-08, D-18, D-19, D-20, D-21.
- **Assumptions (all synthetic, illustrative only):**
  - **Daily event order:** (1) receive purchases due that day → `Purchase received` movement + batch; (2) write off batches with `expiry_date < today` and `remaining_qty > 0` → `Expiry write-off` movement; (3) fulfil demand with FEFO (earliest `expiry_date` first, tie-break `batch_id`) among batches with `expiry_date >= today` → one `sales` header per day with units sold, one `sale_items` line per (day, medicine) with `sold_qty > 0`, and `Sale allocation` movements with `sale_item_id`; (4) `lost_qty = demand_qty − sold_qty`; (5) reorder review using **only** demand from `[day−14, day−1]`.
  - **No lookahead:** reorder decisions never read current or future demand. For the first 14 days (no complete history), `average_daily_demand` falls back to `BASE_DEMAND_BY_MEDICINE` from D-23; for days with partial history, the available past days are averaged.
  - **Reorder point / order-up-to rule:** `lead_time = suppliers.lead_time_days` of the chosen supplier, `reorder_point = avg_daily_demand × (lead_time + buffer_days)`, `inventory_position = on_hand + confirmed_inbound`. Order only when `inventory_position < reorder_point`; order quantity = `round_up_to_multiple(reorder_point + avg_daily_demand × 30 − inventory_position, ORDER_MULTIPLE=10)`.
  - **Policy mix:** `OVERSTOCK_MEDICINES = {1, 6, 18}` with `buffer_days = 90`; `STOCKOUT_PRONE_MEDICINES = {3, 5, 7, 11, 14, 17, 19}` with `buffer_days = 0`; remaining 10 medicines use `buffer_days = 7`. Opening stock is an immediate receipt on `START_DATE` sized by `INITIAL_STOCK_DAYS` (`overstock=120`, `moderate=10`, `tight=1`) × `BASE_DEMAND_BY_MEDICINE`, rounded up to 10.
  - **Shelf life and expiry:** normal shelf life by category = 365–730 days (`SHELF_LIFE_DAYS_BY_CATEGORY`); about 30% of received batches (`SHORT_DATED_PROB = 0.30`) are short-dated with 30–90 days shelf life. `expiry_date = received_date + shelf_life_days`. Expired stock is never sold and is written off as `Expiry write-off`.
  - **Suppliers and lead-time variance:** each medicine uses its lowest `purchase_price` supplier from `medicine_suppliers`; `unit_cost = purchase_price`, `unit_price = medicines.selling_price`. `expected_date = order_date + lead_time_days`; delay = `rng.randint(1, 10)` with probability `1 − reliability_score`, else `0`; `received_date = expected_date + delay`. One `purchases` header per (day, supplier) with `purchase_items` lines.
  - **Pending end-of-window orders:** orders whose `received_date > 2025-12-31` keep `status = 'pending'` and empty `received_date`, and create no `inventory_batches` row or `stock_movements` entry.
  - **Schema extension:** `purchase_items.unit_cost` added to carry `medicine_suppliers.purchase_price` into the batch ledger (project decision, not PDF content).
  - **`remaining_qty` (D-21):** derived strictly as `Σ(signed stock_movements.quantity)` per batch, including `Purchase received`; `0 <= remaining_qty <= received_qty`. `sales.recorded_at` (D-20) is a random time-of-day on `sale_date`, distinct from provenance `created_at`.
- **Reason:** Produces auditable batch-level history with FEFO, supplier delays, some expiry write-offs, some overstock, and some stockouts so both expiry and stockout analytics can be built later, while staying simple and causal.
- **Impact:** `src/data_ingestion/generate_stock_simulation.py`, `tests/check_stock_simulation.py`, the 6 new CSVs plus updated `daily_synthetic_demand.csv` in `data/raw/synthetic/`, and this decision record.

---

## 2. The Five Rules We Should Never Compromise (DA-02 §9)

1. No fake real-world business results.
2. No random train-test splitting for time-series forecasting.
3. No expiry prediction without batch-level data.
4. No reorder recommendation without supplier lead time and incoming stock.
5. No ML model without comparison against a simple baseline.

---

## 3. Discrepancy Register

| # | Discrepancy | Resolution | Status |
| --- | --- | --- | --- |
| 1 | DA-01 has 7 milestones; DA-02 has 10; M1 definitions differ | Track DA-02 M01–M10 primary + DA-01 7-milestone cross-reference (D-05) | Resolved |
| 2 | DA-02 §6.1 says "10 pages" but Part 7 lists 11 page files; DA-01 §7 lists 10 differently named pages | Use 11-file DA-02 tree, flag text mismatch (D-06) | Resolved with documented mismatch |
| 3 | DA-01 §5 vs DA-02 §3.3/§3.5 column names and table granularity differ | DA-02 §3.5 is canonical (D-14) | Resolved |
| 4 | DA-01 §5 lists `Returns` and `External Factors`; DA-02 §3.3 does not list Returns among 13 core tables and places weather/holiday in additional tables | Follow DA-02 core list; Returns/External Factors remain candidates for later schema expansion | **Open — decide in M03** |
| 5 | Full target sizes differ slightly (DA-01: 2–3 years, 100–300 SKUs, 3–5 branches; DA-02: 3 years, 200 SKUs, 5 branches, 15–25 suppliers) | Treat DA-02 §2.4 as the concrete full target; DA-01 ranges as guidance; v1 governed by user's 1 branch / 20 medicines / 3 years rule (D-03, updated by D-17) | Resolved |
| 6 | `suppliers.reliability` is from **DA-01 §5** (not DA-02 §3.3); DA-02 §3.5 uses `reliability_score`; scoring scale is unspecified | Treat `reliability` as DA-01 §5 naming only; use canonical §3.5 name `reliability_score`; define scale in M03 (D-22) | Resolved (naming) / **Open — scale in M03** |
| 7 | Candidate public sources have no verified dataset, license, or date range | Do not assume any; investigate in M02 (D-04) | **Open — M02** |

---

## 4. Risk Register (from DA-02 §9, Planning Only)

| Potential problem | Planned solution |
| --- | --- |
| Real pharmacy data unavailable | Hybrid dataset for full target; synthetic-only v1 |
| Synthetic data unrealistic | Business-rule-based generation, explicitly labelled assumptions |
| Missing sales records | Data quality checks and explicit missing-data handling |
| Seasonal patterns weak | Compare seasonal and non-seasonal models |
| Data leakage | Chronological validation |
| Stockout labels unavailable | Simulation-based labels, clearly disclosed |
| Expiry calculation inaccurate | Batch-level FEFO simulation |
| Incorrect financial savings | Baseline vs optimized simulation only |
| Dashboard slow | SQL aggregation, caching, precomputed outputs |


### D-25 — Database Load Notes (Project Decision)
- `sale_items` has one row per batch allocation, so a (sale, medicine) pair can have 2 rows. Use SUM(quantity) for units sold. This corrects the D-24 wording "one line per (day, medicine)".
- `daily_synthetic_demand` includes `branch_id` and filled `sold_qty`/`lost_qty`.
- `created_at` is stored as TIMESTAMPTZ; `reliability_score` uses a 0 to 1 scale.