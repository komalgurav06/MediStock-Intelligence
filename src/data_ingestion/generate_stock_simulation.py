from datetime import datetime, time, timedelta, timezone
from pathlib import Path
import math
import random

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

# ===== Synthetic stock simulation assumption block (project decision D-24, not medical facts) =====
START_DATE = "2023-01-01"
END_DATE = "2025-12-31"
BRANCH_ID = 1

LOOKBACK_DAYS = 14
ORDER_MULTIPLE = 10
EXTRA_TARGET_DAYS = 30
MAX_DELIVERY_DELAY_DAYS = 10
SHORT_DATED_PROB = 0.30
SHORT_DATED_SHELF_MIN = 30
SHORT_DATED_SHELF_MAX = 90

DEFAULT_BUFFER_DAYS = 7
OVERSTOCK_BUFFER_DAYS = 90
TIGHT_BUFFER_DAYS = 0
OVERSTOCK_MEDICINES = {1, 6, 18}
STOCKOUT_PRONE_MEDICINES = {3, 5, 7, 11, 14, 17, 19}
INITIAL_STOCK_DAYS = {
    "overstock": 120,
    "moderate": 10,
    "tight": 1,
}
FALLBACK_DAILY_DEMAND = 10

SHELF_LIFE_DAYS_BY_CATEGORY = {
    1: 540, 2: 365, 3: 540, 4: 540, 5: 365,
    6: 450, 7: 730, 8: 365, 9: 540, 10: 540,
}
BASE_DEMAND_BY_MEDICINE = {
    1: 22, 2: 16, 3: 6, 4: 12, 5: 5, 6: 18, 7: 4, 8: 10, 9: 7, 10: 20,
    11: 5, 12: 8, 13: 7, 14: 2, 15: 9, 16: 12, 17: 4, 18: 15, 19: 3, 20: 14,
}


def policy_for(medicine_id):
    if medicine_id in OVERSTOCK_MEDICINES:
        return "overstock", OVERSTOCK_BUFFER_DAYS, INITIAL_STOCK_DAYS["overstock"]
    if medicine_id in STOCKOUT_PRONE_MEDICINES:
        return "tight", TIGHT_BUFFER_DAYS, INITIAL_STOCK_DAYS["tight"]
    return "moderate", DEFAULT_BUFFER_DAYS, INITIAL_STOCK_DAYS["moderate"]


def round_up_to_multiple(value, multiple):
    if value <= 0:
        return 0
    return int(math.ceil(value / multiple) * multiple)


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
    rng = np.random.default_rng(SEED)
    py_rng = random.Random(SEED)
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    medicines = pd.read_csv(INPUT_DIR / "medicines.csv")
    suppliers = pd.read_csv(INPUT_DIR / "suppliers.csv")
    medicine_suppliers = pd.read_csv(INPUT_DIR / "medicine_suppliers.csv")
    demand = pd.read_csv(INPUT_DIR / "daily_synthetic_demand.csv")
    demand["date"] = pd.to_datetime(demand["date"])

    dates = pd.date_range(START_DATE, END_DATE, freq="D")
    end_date = dates[-1]
    medicine_ids = sorted(int(x) for x in medicines["medicine_id"])
    medicine_info = {
        int(row.medicine_id): {
            "category_id": int(row.category_id),
            "selling_price": float(row.selling_price),
        }
        for row in medicines.itertuples(index=False)
    }
    supplier_info = {
        int(row.supplier_id): {
            "lead_time_days": int(row.lead_time_days),
            "reliability_score": float(row.reliability_score),
        }
        for row in suppliers.itertuples(index=False)
    }
    preferred_supplier = {}
    unit_cost = {}
    for row in medicine_suppliers.itertuples(index=False):
        mid = int(row.medicine_id)
        sid = int(row.supplier_id)
        price = float(row.purchase_price)
        if mid not in preferred_supplier or (price, sid) < (unit_cost[mid], preferred_supplier[mid]):
            preferred_supplier[mid] = sid
            unit_cost[mid] = price

    policies = {mid: policy_for(mid) for mid in medicine_ids}
    demand_by_key = {
        (int(row.medicine_id), row.date.date()): int(row.demand_qty)
        for row in demand.itertuples(index=False)
    }

    purchases = []
    purchase_items = []
    batches = []
    sales = []
    sale_items = []
    movements = []
    sold_lost = {}

    next_purchase_id = 1
    next_purchase_item_id = 1
    next_batch_id = 1
    next_sale_id = 1
    next_sale_item_id = 1
    next_movement_id = 1
    batch_codes = set()

    batch_state = {}
    inbound_items = []

    def add_batch_and_movement(purchase_id, purchase_item_id, supplier_id,
                               medicine_id, received_date, qty, cost, batch_code=None):
        nonlocal next_batch_id, next_movement_id
        batch_id = next_batch_id
        next_batch_id += 1
        if batch_code is None:
            batch_code = f"B-{purchase_id}-{purchase_item_id}"
        while (BRANCH_ID, medicine_id, batch_code) in batch_codes:
            batch_code = f"B-{purchase_id}-{purchase_item_id}-{batch_id}"
        batch_codes.add((BRANCH_ID, medicine_id, batch_code))

        normal_shelf = SHELF_LIFE_DAYS_BY_CATEGORY[medicine_info[medicine_id]["category_id"]]
        is_short_dated = py_rng.random() < SHORT_DATED_PROB
        if is_short_dated:
            shelf_days = py_rng.randint(SHORT_DATED_SHELF_MIN, SHORT_DATED_SHELF_MAX)
        else:
            shelf_days = normal_shelf
        expiry_date = received_date + timedelta(days=shelf_days)

        batches.append({
            "batch_id": batch_id,
            "batch_code": batch_code,
            "medicine_id": medicine_id,
            "branch_id": BRANCH_ID,
            "supplier_id": supplier_id,
            "received_date": received_date.date().isoformat(),
            "expiry_date": expiry_date.date().isoformat(),
            "received_qty": int(qty),
            "remaining_qty": int(qty),
            "unit_cost": cost,
        })
        batch_state[batch_id] = {
            "medicine_id": medicine_id,
            "expiry_date": expiry_date.date(),
            "remaining_qty": int(qty),
            "received_qty": int(qty),
        }
        movements.append({
            "movement_id": next_movement_id,
            "batch_id": batch_id,
            "movement_type": "Purchase received",
            "quantity": int(qty),
            "date": received_date.date().isoformat(),
            "sale_item_id": None,
        })
        next_movement_id += 1

    # Opening stock: modelled as immediate receipts on START_DATE (initial condition, not a forecast).
    start_ts = pd.Timestamp(START_DATE)
    opening_by_supplier = {}
    for mid in medicine_ids:
        policy_name, _, initial_days = policies[mid]
        open_qty = round_up_to_multiple(BASE_DEMAND_BY_MEDICINE[mid] * initial_days, ORDER_MULTIPLE)
        sid = preferred_supplier[mid]
        opening_by_supplier.setdefault(sid, []).append((mid, open_qty))

    for sid in sorted(opening_by_supplier):
        pid = next_purchase_id
        next_purchase_id += 1
        purchases.append({
            "purchase_id": pid,
            "supplier_id": sid,
            "branch_id": BRANCH_ID,
            "order_date": START_DATE,
            "expected_date": START_DATE,
            "received_date": START_DATE,
            "status": "received",
        })
        for mid, qty in opening_by_supplier[sid]:
            item_id = next_purchase_item_id
            next_purchase_item_id += 1
            purchase_items.append({
                "purchase_item_id": item_id,
                "purchase_id": pid,
                "medicine_id": mid,
                "quantity": int(qty),
                "unit_cost": unit_cost[mid],
            })
            add_batch_and_movement(
                pid, item_id, sid, mid, start_ts, qty, unit_cost[mid],
                batch_code=f"OPEN-{mid}",
            )

    for day in dates:
        day_date = day.date()

        # 1. Receive purchases whose received_date == today.
        still_inbound = []
        for item in inbound_items:
            if item["received_date"] == day_date:
                pid = item["purchase_id"]
                item_id = item["purchase_item_id"]
                qty = item["quantity"]
                sid = item["supplier_id"]
                mid = item["medicine_id"]
                add_batch_and_movement(pid, item_id, sid, mid, day, qty, item["unit_cost"])
            else:
                still_inbound.append(item)
        inbound_items = still_inbound

        # 2. Write off expired stock at start of day (expiry_date < today).
        for bid, state in list(batch_state.items()):
            if state["expiry_date"] < day_date and state["remaining_qty"] > 0:
                qty = state["remaining_qty"]
                movements.append({
                    "movement_id": next_movement_id,
                    "batch_id": bid,
                    "movement_type": "Expiry write-off",
                    "quantity": -int(qty),
                    "date": day_date.isoformat(),
                    "sale_item_id": None,
                })
                next_movement_id += 1
                state["remaining_qty"] = 0

        # 3. FEFO allocation for today's demand.
        day_sale_items = []
        for mid in medicine_ids:
            demand_qty = demand_by_key[(mid, day_date)]
            remaining_need = demand_qty
            eligible = [
                (state["expiry_date"], bid, state)
                for bid, state in batch_state.items()
                if state["medicine_id"] == mid
                and state["expiry_date"] >= day_date
                and state["remaining_qty"] > 0
            ]
            eligible.sort(key=lambda x: (x[0], x[1]))
            allocated_total = 0
            for _, bid, state in eligible:
                if remaining_need <= 0:
                    break
                take = min(remaining_need, state["remaining_qty"])
                state["remaining_qty"] -= take
                remaining_need -= take
                allocated_total += take
                sale_item_id = next_sale_item_id
                next_sale_item_id += 1
                day_sale_items.append({
                    "sale_item_id": sale_item_id,
                    "medicine_id": mid,
                    "quantity": int(take),
                    "unit_price": medicine_info[mid]["selling_price"],
                })
                movements.append({
                    "movement_id": next_movement_id,
                    "batch_id": bid,
                    "movement_type": "Sale allocation",
                    "quantity": -int(take),
                    "date": day_date.isoformat(),
                    "sale_item_id": sale_item_id,
                })
                next_movement_id += 1
            sold_lost[(mid, day_date)] = (allocated_total, demand_qty - allocated_total)

        if day_sale_items:
            sale_id = next_sale_id
            next_sale_id += 1
            recorded_at = datetime.combine(day_date, time(py_rng.randint(8, 21), py_rng.randint(0, 59)))
            sales.append({
                "sale_id": sale_id,
                "sale_date": day_date.isoformat(),
                "branch_id": BRANCH_ID,
                "recorded_at": recorded_at.isoformat(timespec="minutes"),
            })
            for item in day_sale_items:
                sale_items.append({
                    "sale_item_id": item["sale_item_id"],
                    "sale_id": sale_id,
                    "medicine_id": item["medicine_id"],
                    "quantity": item["quantity"],
                    "unit_price": item["unit_price"],
                })

        # 4. Reorder review using ONLY demand from [day-LOOKBACK_DAYS, day-1].
        past_dates = [
            day - timedelta(days=offset)
            for offset in range(1, LOOKBACK_DAYS + 1)
            if (day - timedelta(days=offset)).date() >= dates[0].date()
        ]
        on_hand = {
            mid: sum(
                state["remaining_qty"]
                for state in batch_state.values()
                if state["medicine_id"] == mid
            )
            for mid in medicine_ids
        }
        confirmed_inbound = {mid: 0 for mid in medicine_ids}
        for item in inbound_items:
            confirmed_inbound[item["medicine_id"]] += item["quantity"]

        orders_by_supplier = {}
        for mid in medicine_ids:
            if past_dates:
                avg_daily_demand = sum(
                    demand_by_key.get((mid, p.date()), 0) for p in past_dates
                ) / len(past_dates)
            else:
                avg_daily_demand = float(BASE_DEMAND_BY_MEDICINE[mid])

            _, buffer_days, _ = policies[mid]
            sid = preferred_supplier[mid]
            lead_time = supplier_info[sid]["lead_time_days"]
            reorder_point = avg_daily_demand * (lead_time + buffer_days)
            inventory_position = on_hand[mid] + confirmed_inbound[mid]
            if inventory_position < reorder_point:
                target = reorder_point + avg_daily_demand * EXTRA_TARGET_DAYS
                order_qty = round_up_to_multiple(target - inventory_position, ORDER_MULTIPLE)
                if order_qty > 0:
                    orders_by_supplier.setdefault(sid, []).append((mid, order_qty, avg_daily_demand))

        for sid in sorted(orders_by_supplier):
            lead_time = supplier_info[sid]["lead_time_days"]
            reliability = supplier_info[sid]["reliability_score"]
            expected_date = (day + timedelta(days=lead_time)).date()
            if py_rng.random() < (1.0 - reliability):
                delay = py_rng.randint(1, MAX_DELIVERY_DELAY_DAYS)
            else:
                delay = 0
            actual_date = expected_date + timedelta(days=delay)
            if actual_date <= end_date.date():
                status = "received"
                received_date_str = actual_date.isoformat()
            else:
                status = "pending"
                received_date_str = ""

            pid = next_purchase_id
            next_purchase_id += 1
            purchases.append({
                "purchase_id": pid,
                "supplier_id": sid,
                "branch_id": BRANCH_ID,
                "order_date": day_date.isoformat(),
                "expected_date": expected_date.isoformat(),
                "received_date": received_date_str,
                "status": status,
            })
            for mid, order_qty, _ in orders_by_supplier[sid]:
                item_id = next_purchase_item_id
                next_purchase_item_id += 1
                purchase_items.append({
                    "purchase_item_id": item_id,
                    "purchase_id": pid,
                    "medicine_id": mid,
                    "quantity": int(order_qty),
                    "unit_cost": unit_cost[mid],
                })
                if status == "received":
                    inbound_items.append({
                        "purchase_id": pid,
                        "purchase_item_id": item_id,
                        "supplier_id": sid,
                        "medicine_id": mid,
                        "quantity": int(order_qty),
                        "unit_cost": unit_cost[mid],
                        "received_date": actual_date,
                    })

    # Derive remaining_qty strictly from signed stock_movements (D-21).
    movement_sums = {}
    for move in movements:
        movement_sums[move["batch_id"]] = movement_sums.get(move["batch_id"], 0) + move["quantity"]
    for row in batches:
        row["remaining_qty"] = movement_sums.get(row["batch_id"], 0)

    demand["sold_qty"] = [sold_lost[(int(row.medicine_id), row.date.date())][0] for row in demand.itertuples(index=False)]
    demand["lost_qty"] = [sold_lost[(int(row.medicine_id), row.date.date())][1] for row in demand.itertuples(index=False)]
    demand["date"] = demand["date"].dt.date.astype(str)

    sales_df = add_provenance(pd.DataFrame(sales))
    sale_items_df = add_provenance(pd.DataFrame(sale_items))
    purchases_df = add_provenance(pd.DataFrame(purchases))
    purchase_items_df = add_provenance(pd.DataFrame(purchase_items))
    batches_df = add_provenance(pd.DataFrame(batches))
    movements_df = add_provenance(pd.DataFrame(movements))
    demand_df = add_provenance(demand)

    save_csv(purchases_df, "purchases.csv")
    save_csv(purchase_items_df, "purchase_items.csv")
    save_csv(batches_df, "inventory_batches.csv")
    save_csv(sales_df, "sales.csv")
    save_csv(sale_items_df, "sale_items.csv")
    save_csv(movements_df, "stock_movements.csv")
    save_csv(demand_df, "daily_synthetic_demand.csv")

    print("\nSummary:")
    print(f"Purchases: {len(purchases_df)} (pending: {(purchases_df['status'] == 'pending').sum()})")
    print(f"Write-off movements: {(movements_df['movement_type'] == 'Expiry write-off').sum()}")
    print(f"Stockout days: {(demand_df['lost_qty'] > 0).sum()} of {len(demand_df)}")
    print(f"Fill rate: {demand_df['sold_qty'].sum() / demand_df['demand_qty'].sum():.4f}")
    print("Movement counts by type:")
    print(movements_df["movement_type"].value_counts().sort_index().to_string())


if __name__ == "__main__":
    main()
