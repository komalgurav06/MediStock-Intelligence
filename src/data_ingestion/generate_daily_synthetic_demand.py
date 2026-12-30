from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

SEED = 42
GENERATION_VERSION = "v1.0"
DATA_SOURCE = "synthetic"
IS_SYNTHETIC = True
CREATED_AT = datetime.now(timezone.utc).isoformat(timespec="seconds")

ROOT = Path(__file__).resolve().parents[2]
INPUT_DIR = ROOT / "data" / "raw" / "synthetic"
OUTPUT_DIR = ROOT / "data" / "raw" / "synthetic"

# ===== Synthetic demand assumption block (project decision D-23, not medical facts) =====
START_DATE = "2023-01-01"
END_DATE = "2025-12-31"
BRANCH_ID = 1
WEEKDAY_FACTOR = 1.00   # Monday-Friday multiplier
WEEKEND_FACTOR = 0.85   # Saturday-Sunday multiplier (illustrative assumption)

# Base daily demand (units/day) per medicine_id before weekday/season/profile effects.
BASE_DEMAND_BY_MEDICINE = {
    1: 22, 2: 16, 3: 6, 4: 12, 5: 5, 6: 18, 7: 4, 8: 10, 9: 7, 10: 20,
    11: 5, 12: 8, 13: 7, 14: 2, 15: 9, 16: 12, 17: 4, 18: 15, 19: 3, 20: 14,
}

# Demand variability profile per medicine_id (synthetic assumption, not medical fact).
# - stable: Poisson demand around the expected daily mean (low CV, target X).
# - moderate: gamma-Poisson (overdispersed) demand (medium CV, target Y).
# - intermittent: many zero-demand days with occasional Poisson spikes (high CV, target Z).
DEMAND_PROFILE_BY_MEDICINE = {
    1: "stable",       # Analgesic 500
    2: "stable",       # Analgesic 650
    3: "moderate",     # Analgesic gel
    4: "stable",       # Antihistamine tablet
    5: "moderate",     # Antihistamine syrup
    6: "stable",       # Antacid tablet
    7: "moderate",     # Antacid suspension
    8: "stable",       # Antibiotic 250
    9: "moderate",     # Antibiotic 500
    10: "stable",      # Antipyretic tablet
    11: "moderate",    # Antipyretic suspension
    12: "stable",      # Antiseptic solution
    13: "stable",      # Antiseptic ointment
    14: "intermittent",  # Bronchodilator inhaler (low-volume, occasional spikes)
    15: "stable",      # Bronchodilator tablet
    16: "stable",      # Electrolyte powder
    17: "intermittent",  # Electrolyte solution (low-volume, occasional spikes)
    18: "stable",      # Multivitamin tablet
    19: "intermittent",  # Multivitamin syrup (low-volume, occasional spikes)
    20: "stable",      # ORS sachet
}

# Profile parameters (synthetic assumptions).
MODERATE_GAMMA_SHAPE = 3.0  # gamma-Poisson overdispersion; tuned so moderate medicines land in Y
INTERMITTENT_ACTIVE_PROB = 0.30  # probability a day has any demand (many zero days)
INTERMITTENT_SPIKE_MULTIPLIER = 2.2  # spike size when demand occurs

# Seasonal multipliers by category_id (month -> factor).
# This is a synthetic pattern only, not a medical fact.
SUMMER_MONTHS = {3, 4, 5, 6}
MONSOON_MONTHS = {7, 8, 9}
WINTER_MONTHS = {12, 1, 2}

SEASON_FACTOR_BY_CATEGORY = {
    1: {m: 1.10 for m in WINTER_MONTHS},                        # Analgesic
    2: {m: 1.10 for m in WINTER_MONTHS},                        # Antihistamine
    3: {},                                                      # Antacid (no seasonal rule)
    4: {},                                                      # Antibiotic (no seasonal rule)
    5: {m: 1.15 for m in WINTER_MONTHS} | {m: 1.05 for m in MONSOON_MONTHS},  # Antipyretic
    6: {},                                                      # Antiseptic (no seasonal rule)
    7: {m: 1.15 for m in WINTER_MONTHS},                        # Bronchodilator
    8: {m: 1.20 for m in SUMMER_MONTHS},                        # Electrolyte
    9: {},                                                      # Multivitamin (no seasonal rule)
    10: {m: 1.25 for m in SUMMER_MONTHS},                       # Oral Rehydration
}
# ===== End assumption block =====


def add_provenance(frame):
    frame = frame.copy()
    frame["data_source"] = DATA_SOURCE
    frame["is_synthetic"] = IS_SYNTHETIC
    frame["generation_version"] = GENERATION_VERSION
    frame["created_at"] = CREATED_AT
    return frame


def xyz_class(cv):
    if cv <= 0.50:
        return "X"
    if cv <= 1.00:
        return "Y"
    return "Z"


def generate_demand_qty(rng, expected_mean, profile):
    expected_mean = max(float(expected_mean), 0.0)
    if profile == "stable":
        return int(rng.poisson(expected_mean))
    if profile == "moderate":
        # Gamma-Poisson gives overdispersed counts (more variable than plain Poisson).
        lam = expected_mean * rng.gamma(shape=MODERATE_GAMMA_SHAPE, scale=1.0 / MODERATE_GAMMA_SHAPE)
        return int(rng.poisson(lam))
    if profile == "intermittent":
        # Many zero days, occasional spikes when demand occurs.
        if rng.random() < INTERMITTENT_ACTIVE_PROB:
            spike_mean = expected_mean * INTERMITTENT_SPIKE_MULTIPLIER / INTERMITTENT_ACTIVE_PROB
            return int(rng.poisson(spike_mean))
        return 0
    raise ValueError(f"Unknown demand profile: {profile}")


def main():
    rng = np.random.default_rng(SEED)
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    medicines = pd.read_csv(INPUT_DIR / "medicines.csv")
    needed = {"medicine_id", "category_id"}
    missing = needed - set(medicines.columns)
    if missing:
        raise ValueError(f"medicines.csv is missing required columns: {sorted(missing)}")

    missing_base = set(medicines["medicine_id"]) - set(BASE_DEMAND_BY_MEDICINE)
    if missing_base:
        raise ValueError(f"Missing base demand for medicine_ids: {sorted(missing_base)}")
    missing_profile = set(medicines["medicine_id"]) - set(DEMAND_PROFILE_BY_MEDICINE)
    if missing_profile:
        raise ValueError(f"Missing demand profile for medicine_ids: {sorted(missing_profile)}")

    dates = pd.date_range(START_DATE, END_DATE, freq="D")
    rows = []
    for medicine in medicines.itertuples(index=False):
        medicine_id = int(medicine.medicine_id)
        category_id = int(medicine.category_id)
        base_demand = BASE_DEMAND_BY_MEDICINE[medicine_id]
        profile = DEMAND_PROFILE_BY_MEDICINE[medicine_id]
        category_rules = SEASON_FACTOR_BY_CATEGORY.get(category_id, {})

        for day in dates:
            weekday_or_weekend = WEEKEND_FACTOR if day.weekday() >= 5 else WEEKDAY_FACTOR
            season_factor = category_rules.get(day.month, 1.0)
            expected_mean = base_demand * weekday_or_weekend * season_factor
            demand_qty = generate_demand_qty(rng, expected_mean, profile)

            rows.append({
                "date": day.date().isoformat(),
                "branch_id": BRANCH_ID,
                "medicine_id": medicine_id,
                "demand_qty": demand_qty,
            })

    demand = pd.DataFrame(rows)
    demand = add_provenance(demand)
    output_path = OUTPUT_DIR / "daily_synthetic_demand.csv"
    demand.to_csv(output_path, index=False)

    print(f"Wrote daily_synthetic_demand.csv: {len(demand)} rows")
    print(f"Date range: {START_DATE} to {END_DATE} ({len(dates)} days)")
    print(f"Medicines: {medicines['medicine_id'].nunique()}")

    print("\nCV by medicine (std/mean of daily demand) and XYZ class:")
    summary = (
        demand.groupby("medicine_id")["demand_qty"]
        .agg(["mean", "std"])
        .reset_index()
    )
    summary["cv"] = summary["std"] / summary["mean"]
    summary["xyz_class"] = summary["cv"].apply(xyz_class)
    profile_df = pd.DataFrame(
        [{"medicine_id": k, "profile": v} for k, v in DEMAND_PROFILE_BY_MEDICINE.items()]
    )
    summary = summary.merge(profile_df, on="medicine_id", how="left")
    summary = summary.sort_values("medicine_id")
    for row in summary.itertuples(index=False):
        print(
            f"medicine_id={int(row.medicine_id):2d} profile={row.profile:12s} "
            f"mean={row.mean:6.2f} std={row.std:6.2f} cv={row.cv:5.3f} class={row.xyz_class}"
        )
    print("\nClass counts:")
    print(summary["xyz_class"].value_counts().sort_index().to_string())


if __name__ == "__main__":
    main()
