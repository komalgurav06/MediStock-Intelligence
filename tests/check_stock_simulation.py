from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
INPUT_DIR = ROOT / "data" / "raw" / "synthetic"
PROVENANCE = ["data_source", "is_synthetic", "generation_version", "created_at"]
TABLES = [
    "purchases", "purchase_items", "inventory_batches", "sales",
    "sale_items", "stock_movements", "daily_synthetic_demand",
]
BRANCH_TABLES = ["purchases", "inventory_batches", "sales", "daily_synthetic_demand"]


def load(name):
    return pd.read_csv(INPUT_DIR / f"{name}.csv")


def main():
    data = {name: load(name) for name in TABLES + ["medicines", "suppliers", "medicine_suppliers"]}
    pur, pi, bat, sal, si, mov, dem = [data[n] for n in TABLES]
    meds, sup = data["medicines"], data["suppliers"]

    for name in TABLES:
        frame = data[name]
        assert all(col in frame.columns for col in PROVENANCE), name
        assert (frame["data_source"] == "synthetic").all(), name
        assert frame["is_synthetic"].all(), name
        assert (frame["generation_version"] == "v1.0").all(), name
    print("Provenance OK")

    for name, key in [
        ("purchases", "purchase_id"),
        ("purchase_items", "purchase_item_id"),
        ("inventory_batches", "batch_id"),
        ("sales", "sale_id"),
        ("sale_items", "sale_item_id"),
        ("stock_movements", "movement_id"),
    ]:
        assert data[name][key].is_unique, name
    assert not bat.duplicated(["branch_id", "medicine_id", "batch_code"]).any()
    assert not dem.duplicated(["date", "medicine_id"]).any()
    print("Keys OK")

    for name in BRANCH_TABLES:
        assert (data[name]["branch_id"] == 1).all(), name
    assert set(pur["supplier_id"]) <= set(sup["supplier_id"])
    assert set(pi["purchase_id"]) <= set(pur["purchase_id"])
    assert set(pi["medicine_id"]) <= set(meds["medicine_id"])
    assert set(bat["medicine_id"]) <= set(meds["medicine_id"])
    assert set(bat["supplier_id"]) <= set(sup["supplier_id"])
    assert set(si["sale_id"]) <= set(sal["sale_id"])
    assert set(si["medicine_id"]) <= set(meds["medicine_id"])
    assert set(mov["batch_id"]) <= set(bat["batch_id"])
    assert set(mov["sale_item_id"].dropna()) <= set(si["sale_item_id"])
    print("Branch and foreign keys OK")

    assert mov.loc[mov["movement_type"] == "Sale allocation", "sale_item_id"].notna().all()
    assert mov.loc[mov["movement_type"] != "Sale allocation", "sale_item_id"].isna().all()
    assert (mov["quantity"] != 0).all()
    assert (mov.loc[mov["movement_type"] == "Purchase received", "quantity"] > 0).all()
    assert (mov.loc[mov["movement_type"].isin(["Sale allocation", "Expiry write-off"]), "quantity"] < 0).all()
    print("Movement signs and sale_item_id OK")

    assert (pur["order_date"] <= pur["expected_date"]).all()
    received = pur[pur["status"] == "received"]
    pending = pur[pur["status"] == "pending"]
    assert (received["expected_date"] <= received["received_date"]).all()
    assert pending["received_date"].isna().all()
    assert set(pur["status"]) <= {"received", "pending"}
    assert (bat["expiry_date"] > bat["received_date"]).all()
    assert (pd.to_datetime(sal["recorded_at"]).dt.date == pd.to_datetime(sal["sale_date"]).dt.date).all()
    assert pd.to_datetime(mov["date"]).min() >= pd.Timestamp("2023-01-01")
    assert pd.to_datetime(mov["date"]).max() <= pd.Timestamp("2025-12-31")
    print("Dates and purchase status OK")

    assert ((dem["sold_qty"] + dem["lost_qty"]) == dem["demand_qty"]).all()
    assert (dem["sold_qty"] >= 0).all() and (dem["lost_qty"] >= 0).all()
    si_with_date = si.merge(sal[["sale_id", "sale_date"]], on="sale_id")
    si_day = si_with_date.groupby(["sale_date", "medicine_id"], as_index=False)["quantity"].sum()
    merged = dem.merge(si_day, left_on=["date", "medicine_id"], right_on=["sale_date", "medicine_id"], how="left")
    merged["quantity"] = merged["quantity"].fillna(0)
    assert (merged["quantity"] == merged["sold_qty"]).all()
    print("Demand reconciliation OK")

    movement_sums = mov.groupby("batch_id")["quantity"].sum().rename("calc_remaining")
    batches_checked = bat.join(movement_sums, on="batch_id")
    assert (batches_checked["remaining_qty"] == batches_checked["calc_remaining"]).all()
    assert (batches_checked["remaining_qty"] >= 0).all()
    assert (batches_checked["remaining_qty"] <= batches_checked["received_qty"]).all()
    print("remaining_qty from movements OK")

    expiry_by_batch = bat.set_index("batch_id")["expiry_date"].to_dict()
    sale_mov = mov[mov["movement_type"] == "Sale allocation"].copy()
    sale_mov["expiry_date"] = sale_mov["batch_id"].map(expiry_by_batch)
    assert (sale_mov["date"] <= sale_mov["expiry_date"]).all()
    writeoffs = mov[mov["movement_type"] == "Expiry write-off"].copy()
    writeoffs["expiry_date"] = writeoffs["batch_id"].map(expiry_by_batch)
    assert (writeoffs["date"] > writeoffs["expiry_date"]).all()
    print("Expired stock never sold OK")

    print("\nCounts:")
    print(f"Purchases: {len(pur)} (pending: {len(pending)}, delayed: {(received['received_date'] > received['expected_date']).sum()})")
    print(f"Write-off movements: {len(writeoffs)} (units written off: {int((-writeoffs['quantity']).sum())})")
    print(f"Stockout days: {int((dem['lost_qty'] > 0).sum())} of {len(dem)}")
    print(f"Fill rate: {dem['sold_qty'].sum() / dem['demand_qty'].sum():.4f}")
    print("Movement counts by type:")
    print(mov["movement_type"].value_counts().sort_index().to_string())


if __name__ == "__main__":
    main()
