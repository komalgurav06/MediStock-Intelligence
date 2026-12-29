from datetime import datetime, timezone
from pathlib import Path
import random

import pandas as pd

SEED = 42
GENERATION_VERSION = "v1.0"
DATA_SOURCE = "synthetic"
IS_SYNTHETIC = True
CREATED_AT = datetime.now(timezone.utc).isoformat(timespec="seconds")

ROOT = Path(__file__).resolve().parents[2]
OUTPUT_DIR = ROOT / "data" / "raw" / "synthetic"


def add_provenance(frame):
    frame = frame.copy()
    frame["data_source"] = DATA_SOURCE
    frame["is_synthetic"] = IS_SYNTHETIC
    frame["generation_version"] = GENERATION_VERSION
    frame["created_at"] = CREATED_AT
    return frame


def save_csv(frame, filename):
    frame.to_csv(OUTPUT_DIR / filename, index=False)
    print(f"Wrote {filename}: {len(frame)} rows")


def main():
    rng = random.Random(SEED)
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    branches = pd.DataFrame([
        {"branch_id": 1, "branch_name": "Fictional Central Pharmacy", "city": "Demo City"}
    ])

    category_names = [
        "Analgesic",
        "Antihistamine",
        "Antacid",
        "Antibiotic",
        "Antipyretic",
        "Antiseptic",
        "Bronchodilator",
        "Electrolyte",
        "Multivitamin",
        "Oral Rehydration",
    ]
    categories = pd.DataFrame({
        "category_id": range(1, len(category_names) + 1),
        "category_name": category_names,
    })

    medicine_specs = [
        ("Generic Analgesic Tablet 500 mg", 1, "tablet", 1.20, 2.50),
        ("Generic Analgesic Tablet 650 mg", 1, "tablet", 1.60, 3.20),
        ("Generic Analgesic Gel 30 g", 1, "tube", 15.00, 27.00),
        ("Generic Antihistamine Tablet 10 mg", 2, "tablet", 0.90, 2.00),
        ("Generic Antihistamine Syrup 100 ml", 2, "bottle", 18.00, 32.00),
        ("Generic Antacid Tablet", 3, "tablet", 1.10, 2.40),
        ("Generic Antacid Suspension 200 ml", 3, "bottle", 22.00, 38.00),
        ("Generic Antibiotic Capsule 250 mg", 4, "capsule", 4.50, 8.00),
        ("Generic Antibiotic Capsule 500 mg", 4, "capsule", 7.20, 12.50),
        ("Generic Antipyretic Tablet 500 mg", 5, "tablet", 1.00, 2.20),
        ("Generic Antipyretic Suspension 100 ml", 5, "bottle", 16.00, 28.00),
        ("Generic Antiseptic Solution 100 ml", 6, "bottle", 14.00, 25.00),
        ("Generic Antiseptic Ointment 20 g", 6, "tube", 12.00, 22.00),
        ("Generic Bronchodilator Inhaler", 7, "inhaler", 85.00, 140.00),
        ("Generic Bronchodilator Tablet", 7, "tablet", 2.80, 5.50),
        ("Generic Electrolyte Powder Sachet", 8, "sachet", 3.00, 6.00),
        ("Generic Electrolyte Solution 200 ml", 8, "bottle", 19.00, 34.00),
        ("Generic Multivitamin Tablet", 9, "tablet", 3.50, 7.00),
        ("Generic Multivitamin Syrup 200 ml", 9, "bottle", 28.00, 48.00),
        ("Generic Oral Rehydration Sachet", 10, "sachet", 2.50, 5.00),
    ]
    medicines = pd.DataFrame(
        [
            {
                "medicine_id": index,
                "medicine_name": name,
                "category_id": category_id,
                "unit": unit,
                "selling_price": selling_price,
                "purchase_cost": purchase_cost,
                "is_active": True,
            }
            for index, (name, category_id, unit, purchase_cost, selling_price) in enumerate(
                medicine_specs, start=1
            )
        ]
    )

    supplier_names = [
        "Fictional Sunrise Supply Co.",
        "Fictional Northstar Pharma Wholesale",
        "Fictional Blueowl Medical Traders",
        "Fictional Pinehill Distributors",
        "Fictional Cloudberry Med Supply",
    ]
    suppliers = pd.DataFrame({
        "supplier_id": range(1, len(supplier_names) + 1),
        "supplier_name": supplier_names,
        "lead_time_days": [rng.randint(3, 10) for _ in supplier_names],
        "reliability_score": [round(rng.uniform(0.80, 0.99), 2) for _ in supplier_names],
    })

    link_rows = []
    for row in medicines.itertuples(index=False):
        chosen_suppliers = rng.sample(list(suppliers["supplier_id"]), rng.randint(1, 3))
        for supplier_id in chosen_suppliers:
            link_rows.append({
                "medicine_id": row.medicine_id,
                "supplier_id": supplier_id,
                "purchase_price": round(row.purchase_cost * rng.uniform(0.95, 1.05), 2),
            })
    medicine_suppliers = pd.DataFrame(link_rows)

    save_csv(add_provenance(branches), "branches.csv")
    save_csv(add_provenance(categories), "categories.csv")
    save_csv(add_provenance(medicines), "medicines.csv")
    save_csv(add_provenance(suppliers), "suppliers.csv")
    save_csv(add_provenance(medicine_suppliers), "medicine_suppliers.csv")


if __name__ == "__main__":
    main()
