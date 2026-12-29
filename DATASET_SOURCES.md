# Dataset Sources and Provenance

**Project:** MediStock Intelligence  
**Document status:** Milestone 1 source strategy — no public dataset has been downloaded or verified, and no synthetic data has been generated yet.  
**Source documents:** `docs/DA - 01.pdf` (§5, §6), `docs/DA - 02.pdf` (Part 2, §9)

---

## 1. Golden Rule

> **No invented sources, licenses, or results.** Every public source below is an *unverified candidate to investigate*, not an acquired dataset. No license, date range, row count, or schema is claimed for any public source until it is actually downloaded and inspected. All first-version data is **100% synthetic** and must be labelled as such everywhere it appears (tables, notebooks, dashboard, reports, README).

DA-02 Part 2 states that public datasets can provide real sales patterns and external information, but a single public dataset containing complete pharmacy batch-level expiry, supplier lead-time, and multi-branch transfer history is unlikely to exist. That is why the **full target** uses a hybrid strategy, while the **first version** uses synthetic-only data for simplicity and full control.

---

## 2. Data Categories (DA-02 §2.1)

1. Public sales and demand data.
2. Public medicine and external information.
3. Custom-generated pharmacy operational data.
4. Derived analytical datasets.

---

## 3. First Version (v1): Fully Synthetic

User-defined v1 scope:

| Parameter | v1 value |
| --- | --- |
| Branches | 1 |
| Medicine SKUs | 20 |
| Historical period | 3 years |
| Data origin | **Synthetic only** (`is_synthetic = TRUE`) |
| Public datasets used | None |
| Multi-branch transfers | Not applicable (1 branch) |
| Actual row counts / results | **Not yet defined or generated** — to be decided in DA-02 M02 |

**Provenance fields required on every v1 dataset** (DA-02 §2.5):

| Field | v1 value | Meaning |
| --- | --- | --- |
| `data_source` | `'synthetic'` | Origin of the record |
| `is_synthetic` | `TRUE` | Explicit synthetic flag — never omitted |
| `generation_version` | e.g. `v1.0` (to be set in M02) | Generator version for reproducibility |
| `created_at` | timestamp | When the record was generated |

**Planned v1 daily synthetic demand table (project decision D-18, not PDF content):** `daily_synthetic_demand` stores one row per medicine per day with `demand_qty`, `sold_qty`, and `lost_qty`, all synthetic non-negative integers satisfying `sold_qty + lost_qty = demand_qty`. It carries the same provenance fields above (`is_synthetic = TRUE`, `data_source = 'synthetic'`). `purchases` also includes planned `expected_date` and `received_date` to represent supplier delivery variance (D-19).

**Licensing statement for v1:** the synthetic data is original, generated for this project; no third-party dataset license applies to it. No public dataset license is claimed because no public dataset has been acquired.

---

## 4. Candidate Public Sources — To Investigate Later (Unverified)

These are the five categories named in DA-02 §2.2. They are **plans, not sources used**. Full names/links are recorded in `docs/DA - 02.pdf` §2.2.

| # | Candidate source (as named in DA-02) | Intended use (per PDF) | Verification status |
| --- | --- | --- | --- |
| 1 | Kaggle Datasets — search for "pharmacy sales time series", "drug sales forecasting", "medical store inventory", "retail sales datasets" | Historical sales patterns, demand forecasting experiments, EDA | **Not investigated; no specific dataset, license, or date range known** |
| 2 | UCI Machine Learning Repository — retail, sales, time-series datasets | Benchmarking and analytical methodology | **Not investigated; no specific dataset, license, or date range known** |
| 3 | Open-Meteo — Historical Weather API (temperature, precipitation, humidity, etc.) | Weather–demand correlation for seasonal categories | **Not fetched; API terms/license not yet verified** |
| 4 | Open Government Data Platform India — health, demographics, regional/public-health statistics | External contextual variables where a suitable dataset exists | **Not investigated; no specific dataset or license known** |
| 5 | National Centre for Disease Control (NCDC) — publicly published disease surveillance / seasonal health information | Contextual seasonal disease indicators, **not** a substitute for pharmacy sales | **Not investigated; no specific dataset or license known** |

**Important dataset rule (DA-02 §2.2):** a generic retail dataset from Kaggle or UCI does **not** automatically become a pharmacy dataset. If a generic dataset is used, it must never be presented as medicine-specific real evidence. For every public source actually used later, document its original schema, license, date range, and limitations.

Because the GitHub repo is public, only datasets with verified, redistributable licenses may be committed; otherwise store locally and document how to obtain them.

---

## 5. Full-Target Hybrid Origin Map (Later Goal)

From DA-02 §2.3. This is the **later target**, not the v1 reality.

| Dataset | Target origin | Purpose |
| --- | --- | --- |
| Daily medicine sales | Public / synthetic | Demand forecasting |
| Medicine master | Public + synthetic | Medicine information |
| Batch inventory | Synthetic | Expiry intelligence |
| Purchase history | Synthetic | Reorder analysis |
| Supplier details | Synthetic | Lead-time analysis |
| Branch inventory | Synthetic | Stock transfer |
| Weather | Public | Seasonal correlation |
| Holiday calendar | Public | Calendar effects |
| Stockout events | Synthetic | Classification labels |
| Returns | Synthetic | Inventory adjustment |

In v1, **all** of the applicable tables above are synthetic. Weather and holiday public feeds are deferred; any calendar/weather-like fields used in v1 must be explicitly marked synthetic or omitted rather than treated as real external data.

---

## 6. Dataset Size: Full Target vs First Version

Full target from DA-02 §2.4 (planning targets, **not actual volume**):

| Parameter | Full target |
| --- | --- |
| Historical period | 3 years |
| Pharmacy branches | 5 |
| Medicine SKUs | 200 |
| Suppliers | 15–25 |
| Daily sales records | Approximately 2 lakh–5 lakh |
| Batch records | 2,000–5,000 |
| Purchase records | 5,000–10,000 |
| Stock movement records | 10,000–30,000 |

DA-01 §5 gives a slightly broader recommendation: 2–3 years of historical sales, 100–300 SKUs, 3–5 branches, batch-level expiry records, supplier lead-time history, daily or weekly sales granularity.

First version (user instruction, updated by project decision D-17): **1 branch, 20 medicines, 3 years**, fully synthetic. Detailed record counts are not fixed in Milestone 1 and will be set in M02.

When synthetic records are generated, realistic constraints and referential integrity must be enforced — no orphan foreign keys, no negative quantities, no batch expiry before receipt.

---

## 7. Synthetic Data Realism Rules (DA-02 §2.5)

Random values alone are not sufficient. Generated records should reflect interconnected business behaviour:

- Summer may increase demand for selected categories.
- Monsoon may change demand patterns for selected categories.
- Weekend and weekday sales may differ.
- Supplier delays may increase stockout risk (`purchases.received_date` vs `purchases.expected_date`, D-19).
- Unfulfilled synthetic demand is recorded as `lost_qty` alongside `sold_qty`, with `sold_qty + lost_qty = demand_qty` (D-18).
- Overstocked medicines may have higher expiry exposure.
- High-demand medicines may have higher replenishment frequency.
- Branches should differ in location and customer demand patterns (relevant when more than 1 branch is added).

**Critical caveat:** seasonal relationships are defined as **assumptions**, not medical facts. Models must verify patterns against the actual available sales data. With 3 years of synthetic v1 data, seasonal and year-over-year patterns can be computed, but they still reflect synthetic assumptions and cannot be validated as real-world behaviour.

**Synthetic-label warning:** stockout events and expiry events in v1 are simulated. Any model trained on them learns synthetic assumptions, so results cannot be presented as real pharmacy performance.

Libraries named in DA-02 for future generation: NumPy, Pandas, Faker, SciPy. No generator code is written in Milestone 1.

---

## 8. Status Summary — What Is True Today

| Statement | True today? |
| --- | --- |
| First version will use 1 branch, 20 medicines, 3 years | Yes (user-defined plan, updated by D-17) |
| First version data will be 100% synthetic and clearly labelled | Yes (plan) |
| Any synthetic dataset has been generated | **No** |
| Any public dataset has been downloaded, inspected, or licensed | **No** |
| Any KPI, forecast accuracy, expiry loss, or savings has been measured | **No** |
| Real pharmacy or supplier data is included | **No** |
