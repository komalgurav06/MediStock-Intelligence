# Data Dictionary

**Project:** MediStock Intelligence  
**Document status:** Milestone 1 specification — no data file, CSV, or database table exists yet.  
**Canonical source:** `docs/DA - 02.pdf` §3.5 (initial executable PostgreSQL foundation), §3.3 (core table list), §2.5 (provenance), Part 4 (metric formulas).  
**Alternative/sketch source:** `docs/DA - 01.pdf` §5 (conceptual table list) — see Section 6 for column-name discrepancies.

Every v1 record in every table below is **synthetic** (`is_synthetic = TRUE`, `data_source = 'synthetic'`), belongs to **1 branch**, covers **20 medicines**, and spans **3 years** of history. No actual rows exist yet.

---

## 1. Provenance Fields (Apply to Every Dataset)

From DA-02 §2.5. These fields must be added to all raw and processed datasets, including analytical outputs.

| Column | Type (planned) | Required | Definition |
| --- | --- | --- | --- |
| `data_source` | VARCHAR(50) | Yes | Origin label. In v1: `'synthetic'`. Later: public source name or `'synthetic'`. |
| `is_synthetic` | BOOLEAN | Yes | `TRUE` for all generated records; never omitted. |
| `generation_version` | VARCHAR(20) | Yes | Version of the generator/run that produced the record. |
| `created_at` | TIMESTAMP | Yes | Record creation timestamp (provenance only). Distinct from `sales.recorded_at`, the operational sale timestamp (project decision D-20). |

---

## 2. Defined Foundation Tables (DA-02 §3.5, with Project-Decision Adjustments)

These 7 tables have explicit column definitions and constraints in DA-02 §3.5. Types are PostgreSQL as written there. Two project decisions modify this foundation: `sales.created_at` is renamed to `sales.recorded_at` (D-20), and `inventory_batches.remaining_qty` is calculated from `stock_movements` (D-21). These are **project decisions, not PDF content**. **Spec only — no `.sql` file has been created in Milestone 1.**

### 2.1 `categories`
| Column | Type | Constraints | Definition |
| --- | --- | --- | --- |
| `category_id` | SERIAL | PRIMARY KEY | Surrogate key for a medicine category |
| `category_name` | VARCHAR(100) | UNIQUE NOT NULL | Category name (e.g. analgesic, antihistamine — examples are illustrative, not a fixed list) |

### 2.2 `medicines`
| Column | Type | Constraints | Definition |
| --- | --- | --- | --- |
| `medicine_id` | SERIAL | PRIMARY KEY | Surrogate key for a medicine SKU; v1 has 20 rows |
| `medicine_name` | VARCHAR(200) | NOT NULL | Commercial/display name of the medicine |
| `category_id` | INT | REFERENCES `categories(category_id)` | Category assignment |
| `unit` | VARCHAR(30) | NOT NULL | Dispensing/sale unit (e.g. tablet, sachet, strip) |
| `selling_price` | NUMERIC(12,2) | NOT NULL | Price charged to the customer per unit |
| `purchase_cost` | NUMERIC(12,2) | NOT NULL | Cost paid to the supplier per unit |
| `is_active` | BOOLEAN | DEFAULT TRUE | Whether the SKU is currently active |

### 2.3 `branches`
| Column | Type | Constraints | Definition |
| --- | --- | --- | --- |
| `branch_id` | SERIAL | PRIMARY KEY | Surrogate key for a pharmacy branch; v1 has exactly 1 row |
| `branch_name` | VARCHAR(150) | NOT NULL | Display name of the branch |
| `city` | VARCHAR(100) | NOT NULL | City of the branch |

### 2.4 `suppliers`
| Column | Type | Constraints | Definition |
| --- | --- | --- | --- |
| `supplier_id` | SERIAL | PRIMARY KEY | Surrogate key for a supplier |
| `supplier_name` | VARCHAR(150) | NOT NULL | Supplier name (synthetic in v1) |
| `lead_time_days` | INT | NOT NULL | Ordered-to-received delivery time in days |
| `reliability_score` | NUMERIC(5,2) | — | Supplier reliability indicator; scale to be defined before use |

### 2.5 `sales`
| Column | Type | Constraints | Definition |
| --- | --- | --- | --- |
| `sale_id` | BIGSERIAL | PRIMARY KEY | Surrogate key for one sales transaction |
| `sale_date` | DATE | NOT NULL | Date of the transaction (within the 3-year v1 window) |
| `branch_id` | INT | REFERENCES `branches(branch_id)` | Branch where the sale occurred |
| `recorded_at` | TIMESTAMP | DEFAULT CURRENT_TIMESTAMP | Operational time when the sale was recorded; renamed from DA-02 §3.5 `created_at` to avoid clashing with the provenance field `created_at` (project decision D-20) |

### 2.6 `sale_items`
| Column | Type | Constraints | Definition |
| --- | --- | --- | --- |
| `sale_item_id` | BIGSERIAL | PRIMARY KEY | Surrogate key for one line item |
| `sale_id` | BIGINT | REFERENCES `sales(sale_id)` | Parent transaction; one sale can contain multiple medicines |
| `medicine_id` | INT | REFERENCES `medicines(medicine_id)` | Medicine sold |
| `quantity` | INT | NOT NULL, `CHECK (quantity > 0)` | Units sold on this line |
| `unit_price` | NUMERIC(12,2) | NOT NULL | Selling price per unit at time of sale |

### 2.7 `inventory_batches`
| Column | Type | Constraints | Definition |
| --- | --- | --- | --- |
| `batch_id` | BIGSERIAL | PRIMARY KEY | Surrogate key for a batch at a branch |
| `batch_code` | VARCHAR(100) | NOT NULL | Batch identifier |
| `medicine_id` | INT | REFERENCES `medicines(medicine_id)` | Medicine in the batch |
| `branch_id` | INT | REFERENCES `branches(branch_id)` | Branch holding the batch |
| `supplier_id` | INT | REFERENCES `suppliers(supplier_id)` | Supplier who delivered the batch |
| `received_date` | DATE | NOT NULL | Date batch was received |
| `expiry_date` | DATE | NOT NULL | Expiry date; `CHECK (expiry_date > received_date)` |
| `received_qty` | INT | NOT NULL | Quantity originally received |
| `remaining_qty` | INT | NOT NULL, invariant `>= 0`, `<= received_qty` | Quantity still on hand; **calculated from `stock_movements`**, never stored/updated manually: `Σ(signed movement quantity for the batch)`, including the `Purchase received` movement (project decision D-21) |
| `unit_cost` | NUMERIC(12,2) | NOT NULL | Cost per unit for this batch |
| — | — | `UNIQUE (branch_id, medicine_id, batch_code)` | No duplicate batch codes per branch + medicine |

### 2.8 Foundation Indexes (Specification)
| Index | Table / Columns | Purpose |
| --- | --- | --- |
| `idx_sales_date` | `sales(sale_date)` | Date-range sales queries |
| `idx_sale_items_medicine` | `sale_items(medicine_id)` | Medicine-level aggregation |
| `idx_batches_expiry` | `inventory_batches(expiry_date)` | Expiry alert scans |
| `idx_batches_branch_medicine` | `inventory_batches(branch_id, medicine_id)` | Stock lookup by branch and medicine |

---

## 3. Planned Core Tables — Columns Not Yet Fully Specified in PDFs

DA-02 §3.3 lists these tables with "important columns" only. Exact types, constraints, and any additional columns must be finalized in M03 (Database & Data Engineering). Do not invent missing column definitions. The extra columns noted below (`expected_date`, `received_date`, `sale_item_id`, signed `quantity`) and the `daily_synthetic_demand` table are **project decisions, not PDF content** (DECISIONS.md D-18, D-19, D-21).

| Table | Important columns | Origin | Purpose |
| --- | --- | --- | --- |
| `medicine_suppliers` | medicine_id, supplier_id, purchase_price | DA-02 §3.3 | Many-to-many medicine ↔ supplier pricing |
| `purchases` | purchase_id, supplier_id, branch_id, order_date, status, **expected_date**, **received_date** | DA-02 §3.3 + project decision D-19 | Procurement header; `expected_date` = planned delivery, `received_date` = actual delivery (supports lead-time variance) |
| `purchase_items` | purchase_item_id, purchase_id, medicine_id, quantity | DA-02 §3.3 | Procurement line items |
| `stock_movements` | movement_id, batch_id, movement_type, **quantity (signed, non-zero)**, date, **sale_item_id (nullable)** | DA-02 §3.3 + project decision D-21 | Event-based stock ledger (see §3.2) |
| `transfers` | transfer_id, source_branch, destination_branch, status | DA-02 §3.3 | Inter-branch transfer header (full target only) |
| `transfer_items` | transfer_item_id, transfer_id, batch_id, quantity | DA-02 §3.3 | Inter-branch transfer lines (full target only) |
| `daily_synthetic_demand` | date, medicine_id, demand_qty, sold_qty, lost_qty (+ provenance) | **Project decision D-18 (not PDF content)** | Planned daily synthetic demand table, one row per medicine per day (see §3.1) |

### 3.1 Daily Synthetic Demand Table — `daily_synthetic_demand` (Planned, Project Decision D-18)

One row per medicine per day; v1 has 1 branch, so `(date, medicine_id)` is unique. **Every row is synthetic**: `is_synthetic = TRUE`, `data_source = 'synthetic'`, with `generation_version` and `created_at` provenance fields. This table is a **project decision, not PDF content**.

| Column | Type (planned) | Constraints | Definition |
| --- | --- | --- | --- |
| `date` | DATE | NOT NULL, part of key `(date, medicine_id)` | Calendar day of the synthetic demand record (within the 3-year v1 window) |
| `medicine_id` | INT | NOT NULL, REFERENCES `medicines(medicine_id)` | Medicine the row describes |
| `demand_qty` | INT | NOT NULL, `>= 0` | Total synthetic units demanded that day |
| `sold_qty` | INT | NOT NULL, `>= 0` | Units fulfilled by sales (reconciles with `sale_items.quantity` for that medicine/day) |
| `lost_qty` | INT | NOT NULL, `>= 0` | Synthetic unfulfilled demand (captured as a stockout signal) |
| — | — | `CHECK (sold_qty + lost_qty = demand_qty)` | Mandatory demand reconciliation identity |

If multiple branches are added later, `branch_id` must be added to the key. No rows have been generated yet; these are planned definitions only.

### 3.2 Stock Movement Sign Rule and Derived `remaining_qty` (Project Decision D-21)

**Quantity sign rule:** `stock_movements.quantity` is a signed, non-zero integer (`quantity <> 0`). Positive increases batch stock; negative decreases batch stock.

| `movement_type` (DA-02 §3.6) | `quantity` sign | Condition / note |
| --- | --- | --- |
| Purchase received | `+` | Linked to a received purchase (`purchases.received_date`); credits `received_qty` once, so no separate `received_qty` term is added |
| Sale allocation | `−` | FEFO batch allocation for a `sale_items` line; populates nullable `sale_item_id` |
| Customer return | `+` | After eligibility check |
| Expiry write-off | `−` | Expired batch removed from sellable stock |
| Branch transfer out | `−` | Full target (multiple branches) |
| Branch transfer in | `+` | Full target (multiple branches) |
| Stock adjustment | `+` or `−` | Explicit adjustment with reason; `NULL` `sale_item_id` |

- `stock_movements.sale_item_id` is **nullable** and references `sale_items(sale_item_id)`. It is populated only for `Sale allocation` movements (linking the batch deduction to the exact sale line) and is `NULL` for all other movement types.
- **`remaining_qty` is calculated from movements**, never written directly: `inventory_batches.remaining_qty = Σ(quantity of all stock_movements for that batch)`, **including** the positive `Purchase received` movement. `received_qty` must not be added again, because that movement already credits the received quantity (adding it twice would double-count stock).
- After applying movements, the invariants `0 <= remaining_qty <= received_qty` must hold; `received_qty` is the reference upper bound equal to the initial `Purchase received` credit.
- Expired, recalled, damaged, or quarantined stock is excluded from sellable stock. Stock is derived from movement events, never overwritten manually.

---

## 4. Planned Analytical / External Tables (DA-02 §3.3)

Named in the PDF, **definitions deferred** to later milestones:

`daily_demand_features`, `demand_forecasts`, `stockout_predictions`, `expiry_risk_assessments`, `reorder_recommendations`, `inventory_simulations`, `weather_data`, `holiday_calendar`, `model_evaluations`.

In v1 (fully synthetic), no real public weather or holiday feed is used. `daily_synthetic_demand` (see §3.1) is a separate **planned synthetic table added by project decision D-18**, not one of the PDF-named analytical tables.

---

## 5. Derived Metrics Dictionary (Formulas, Not Computed Results)

| Metric | Definition / Formula | Source |
| --- | --- | --- |
| Total Revenue | Sum of sales revenue | DA-02 §4.1 |
| Total Units Sold | Sum of sold quantities | DA-02 §4.1 |
| Average Daily Sales | Total units / calendar days | DA-02 §4.1 |
| Inventory Turnover | COGS / Average inventory value | DA-02 §4.1 |
| Gross Profit | Revenue − COGS | DA-02 §4.1 |
| Sales Growth | Current period vs previous period | DA-02 §4.1 |
| Days to Expiry | Expiry date − analysis date | DA-02 §4.3 |
| Expiring Quantity | Near-expiry remaining stock | DA-02 §4.3 |
| Expiry Exposure | Financial value of at-risk stock | DA-02 §4.3 |
| Expiry Loss | Value of actual expired stock | DA-02 §4.3 |
| Expected Unsold Quantity | `max(0, BatchStock − ExpectedAllocatedDemand)` under FEFO | DA-02 §4.3 |
| Stock Coverage Days | `AvailableStock / AverageDailyDemand`; infinite/undefined if demand = 0 | DA-02 §4.4 |
| Unfulfilled Demand | Demand not met during stockout | DA-02 §4.4 |
| Service Level / Fill Rate | Fraction of demand fulfilled | DA-02 §4.4 |
| MAE | `(1/n) Σ|Actual − Predicted|` | DA-02 §4.5 |
| RMSE | `sqrt((1/n) Σ(Actual − Predicted)²)` | DA-02 §4.5 |
| WAPE | `(Σ|Actual − Predicted| / Σ|Actual|) × 100` | DA-02 §4.5 |
| ACV | `AnnualDemand × UnitCost` | DA-02 §4.6 |
| CV | `σ / μ` (XYZ: X ≤ 0.50, Y (0.50, 1.00], Z > 1.00 — configurable assumptions) | DA-02 §4.6 |
| Safety Stock | `z × σ_LT` | DA-02 §4.7 |
| Reorder Point (ROP) | `ExpectedLeadTimeDemand + SafetyStock` (`(d × L) + SS` in DA-01) | DA-02 §4.7, DA-01 §6 |
| Inventory Position (IP) | `AvailableStock + ConfirmedInbound − CommittedStock` | DA-02 §3.6 |
| Recommended Order | `max(0, TargetStock − InventoryPosition)` | DA-02 §4.7 |
| Lost Sales Estimate | Unfulfilled demand × selling price (revenue, not profit); in v1 uses synthetic `lost_qty` | DA-02 §4.8 + D-18 |
| Potential Savings | Baseline vs optimized scenario difference — estimate only | DA-02 §4.8 |
| Daily Demand Reconciliation | `sold_qty + lost_qty = demand_qty` (all non-negative, synthetic v1) | Project decision D-18 |
| Batch Remaining Stock | `Σ(signed stock_movements.quantity)` for the batch, including `Purchase received` (no separate `received_qty` term) | Project decision D-21 |
| Supplier Delivery Variance | `received_date − expected_date` on `purchases` | Project decision D-19 |

Accounting note: lost sales revenue is not lost profit; stockout lost profit uses contribution margin and realistically recoverable demand.

---

## 6. Documented Discrepancies Between the Two PDFs

DA-02 §3.5 is treated as the canonical foundation where the two documents differ.

| Topic | DA-01 §5 (conceptual sketch) | DA-02 §3.3 / §3.5 (canonical) |
| --- | --- | --- |
| Medicine price | `unit_price` | `selling_price`, `purchase_cost` |
| Medicine identifier | `name`, `category` (free text) | `medicine_name`, `category_id` (FK) |
| Branch location | `location` | `city` |
| Supplier lead time / reliability | `lead_time`, `reliability` | `lead_time_days` (§3.3), `reliability_score` (§3.5) — `reliability` is **not** in DA-02 §3.3 |
| Sales table | `date`, `medicine_id`, `quantity_sold`, `revenue` | `sales(sale_id, sale_date, branch_id)` + `sale_items(sale_item_id, sale_id, medicine_id, quantity, unit_price)` |
| Current stock | `Inventory(medicine_id, branch_id, current_stock)` | `inventory_batches(...remaining_qty...)` + `stock_movements` |
| Batch quantity | `received_qty`, `remaining_qty`, `expiry_date` | same, plus `batch_code`, `supplier_id`, `received_date`, `unit_cost` |
| Returns / External Factors | Listed in §5 table | Not in §3.3 core list; weather/holiday placed in additional analytical tables |

These differences are logged in `DECISIONS.md` (D-14 and D-22). No schema file has been written yet, so nothing needs to be undone.

---

## 7. Project Decisions That Extend the PDF Schema (Not PDF Content)

| ID | Project decision | Where reflected |
| --- | --- | --- |
| D-17 | v1 history changed from 1 year to **3 years** (still 1 branch, 20 medicines, fully synthetic) | Header, §2.5, §3.1 |
| D-18 | Planned `daily_synthetic_demand` with `demand_qty`, `sold_qty`, `lost_qty` and `sold_qty + lost_qty = demand_qty` | §3, §3.1, §5 |
| D-19 | `expected_date` and `received_date` added to `purchases` | §3, §5 |
| D-20 | `sales.created_at` renamed to `sales.recorded_at` | §1, §2.5 |
| D-21 | Nullable `sale_item_id`, signed `quantity` rule, `remaining_qty` calculated from movements | §2.7, §3, §3.2, §5 |
| D-22 | `reliability` attributed to DA-01 §5 (not DA-02 §3.3); canonical name `reliability_score` from DA-02 §3.5 | §6, `DECISIONS.md` |

Full reasoning for each decision is in `DECISIONS.md`. These are project decisions and must not be cited as PDF content.
