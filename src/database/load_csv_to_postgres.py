import csv
from decimal import Decimal, InvalidOperation
import os
from pathlib import Path

import psycopg2
from dotenv import load_dotenv
from psycopg2.extras import execute_values

ROOT = Path(__file__).resolve().parents[2]
CSV_DIR = ROOT / "data" / "raw" / "synthetic"
SCHEMA_DIR = ROOT / "database" / "schema"

PROVENANCE = ("data_source", "is_synthetic", "generation_version", "created_at")

TABLE_SPECS = [
    {
        "name": "categories",
        "columns": ("category_id", "category_name") + PROVENANCE,
        "primary_key": ("category_id",),
        "nullable": (),
        "serial": "category_id",
    },
    {
        "name": "branches",
        "columns": ("branch_id", "branch_name", "city") + PROVENANCE,
        "primary_key": ("branch_id",),
        "nullable": (),
        "serial": "branch_id",
    },
    {
        "name": "suppliers",
        "columns": ("supplier_id", "supplier_name", "lead_time_days", "reliability_score") + PROVENANCE,
        "primary_key": ("supplier_id",),
        "nullable": (),
        "serial": "supplier_id",
    },
    {
        "name": "medicines",
        "columns": (
            "medicine_id",
            "medicine_name",
            "category_id",
            "unit",
            "selling_price",
            "purchase_cost",
            "is_active",
        ) + PROVENANCE,
        "primary_key": ("medicine_id",),
        "nullable": (),
        "serial": "medicine_id",
    },
    {
        "name": "medicine_suppliers",
        "columns": ("medicine_id", "supplier_id", "purchase_price") + PROVENANCE,
        "primary_key": ("medicine_id", "supplier_id"),
        "nullable": (),
        "serial": None,
    },
    {
        "name": "daily_synthetic_demand",
        "columns": ("date", "branch_id", "medicine_id", "demand_qty")
        + PROVENANCE
        + ("sold_qty", "lost_qty"),
        "primary_key": ("date", "branch_id", "medicine_id"),
        "nullable": (),
        "serial": None,
    },
    {
        "name": "purchases",
        "columns": (
            "purchase_id",
            "supplier_id",
            "branch_id",
            "order_date",
            "expected_date",
            "received_date",
            "status",
        ) + PROVENANCE,
        "primary_key": ("purchase_id",),
        "nullable": ("received_date",),
        "serial": "purchase_id",
    },
    {
        "name": "purchase_items",
        "columns": ("purchase_item_id", "purchase_id", "medicine_id", "quantity", "unit_cost") + PROVENANCE,
        "primary_key": ("purchase_item_id",),
        "nullable": (),
        "serial": "purchase_item_id",
    },
    {
        "name": "inventory_batches",
        "columns": (
            "batch_id",
            "batch_code",
            "medicine_id",
            "branch_id",
            "supplier_id",
            "received_date",
            "expiry_date",
            "received_qty",
            "remaining_qty",
            "unit_cost",
        ) + PROVENANCE,
        "primary_key": ("batch_id",),
        "nullable": (),
        "serial": "batch_id",
    },
    {
        "name": "sales",
        "columns": ("sale_id", "sale_date", "branch_id", "recorded_at") + PROVENANCE,
        "primary_key": ("sale_id",),
        "nullable": (),
        "serial": "sale_id",
    },
    {
        "name": "sale_items",
        "columns": ("sale_item_id", "sale_id", "medicine_id", "quantity", "unit_price") + PROVENANCE,
        "primary_key": ("sale_item_id",),
        "nullable": (),
        "serial": "sale_item_id",
    },
    {
        "name": "stock_movements",
        "columns": ("movement_id", "batch_id", "movement_type", "quantity", "date", "sale_item_id") + PROVENANCE,
        "primary_key": ("movement_id",),
        "nullable": ("sale_item_id",),
        "whole_integer": ("sale_item_id",),
        "serial": "movement_id",
    },
]

CROSS_TABLE_CHECKS = [
    (
        "remaining_qty must equal sum of stock_movements.quantity",
        """
        SELECT COUNT(*)
        FROM inventory_batches AS b
        LEFT JOIN (
            SELECT batch_id, SUM(quantity) AS movement_total
            FROM stock_movements
            GROUP BY batch_id
        ) AS m ON m.batch_id = b.batch_id
        WHERE b.remaining_qty <> COALESCE(m.movement_total, 0)
        """,
    ),
    (
        "each batch must have one Purchase received movement equal to received_qty",
        """
        SELECT COUNT(*)
        FROM (
            SELECT b.batch_id
            FROM inventory_batches AS b
            LEFT JOIN stock_movements AS m ON m.batch_id = b.batch_id
            GROUP BY b.batch_id, b.received_qty
            HAVING COUNT(m.movement_id) FILTER (WHERE m.movement_type = 'Purchase received') <> 1
               OR COALESCE(
                   SUM(m.quantity) FILTER (WHERE m.movement_type = 'Purchase received'),
                   0
               ) <> b.received_qty
        ) AS invalid_batches
        """,
    ),
    (
        "daily_synthetic_demand.sold_qty must equal sold units in sale_items",
        """
        SELECT COUNT(*)
        FROM (
            SELECT d."date", d.branch_id, d.medicine_id
            FROM daily_synthetic_demand AS d
            LEFT JOIN sales AS s
              ON s.sale_date = d."date" AND s.branch_id = d.branch_id
            LEFT JOIN sale_items AS si
              ON si.sale_id = s.sale_id AND si.medicine_id = d.medicine_id
            GROUP BY d."date", d.branch_id, d.medicine_id, d.sold_qty
            HAVING d.sold_qty <> COALESCE(SUM(si.quantity), 0)
        ) AS invalid_demand
        """,
    ),
]


def quote_identifier(name):
    return '"' + name.replace('"', '""') + '"'


def get_connection_settings():
    load_dotenv(dotenv_path=ROOT / ".env", override=False)
    required = ("DB_HOST", "DB_NAME", "DB_USER", "DB_PASSWORD")
    missing = [key for key in required if not os.getenv(key)]
    if missing:
        raise RuntimeError(f"Missing database settings in environment/.env: {', '.join(missing)}")

    try:
        port = int(os.getenv("DB_PORT", "5432"))
    except ValueError as exc:
        raise RuntimeError("DB_PORT must be an integer") from exc
    if not 1 <= port <= 65535:
        raise RuntimeError("DB_PORT must be between 1 and 65535")

    return {
        "host": os.environ["DB_HOST"],
        "port": port,
        "dbname": os.environ["DB_NAME"],
        "user": os.environ["DB_USER"],
        "password": os.environ["DB_PASSWORD"],
        "connect_timeout": 10,
    }


def parse_whole_integer(raw_value, context):
    try:
        number = Decimal(raw_value)
    except InvalidOperation as exc:
        raise RuntimeError(f"{context}: value {raw_value!r} is not numeric") from exc
    if not number.is_finite() or number != number.to_integral_value():
        raise RuntimeError(f"{context}: value {raw_value!r} is not an exact whole integer")
    return int(number)


def read_csv_files():
    expected_names = {spec["name"] for spec in TABLE_SPECS}
    csv_paths = {path.stem: path for path in CSV_DIR.glob("*.csv")}
    missing = sorted(expected_names - set(csv_paths))
    unexpected = sorted(set(csv_paths) - expected_names)
    if missing or unexpected:
        raise RuntimeError(f"CSV file set mismatch. Missing: {missing}; unexpected: {unexpected}")

    csv_rows = {}
    format_notes = []
    for spec in TABLE_SPECS:
        name = spec["name"]
        columns = spec["columns"]
        schema_path = SCHEMA_DIR / f"{name}.sql"
        if not schema_path.is_file():
            raise RuntimeError(f"Schema file not found: {schema_path}")

        with csv_paths[name].open("r", encoding="utf-8-sig", newline="") as handle:
            reader = csv.DictReader(handle)
            fieldnames = reader.fieldnames or []
            if len(fieldnames) != len(columns) or set(fieldnames) != set(columns):
                raise RuntimeError(
                    f"{name}.csv columns disagree with schema. "
                    f"CSV={fieldnames}, expected={list(columns)}"
                )

            rows = []
            whole_integer_columns = spec.get("whole_integer", ())
            decimal_text_counts = {column: 0 for column in whole_integer_columns}
            pk_positions = [columns.index(col) for col in spec["primary_key"]]
            seen_keys = set()
            for line_number, raw_row in enumerate(reader, start=2):
                if None in raw_row or any(value is None for value in raw_row.values()):
                    raise RuntimeError(f"{name}.csv line {line_number} has an invalid field count")

                converted = []
                for column in columns:
                    raw_value = raw_row[column]
                    if column in spec["nullable"] and raw_value == "":
                        converted.append(None)
                    elif column in whole_integer_columns:
                        if any(char in raw_value.lower() for char in (".", "e")):
                            decimal_text_counts[column] += 1
                        converted.append(
                            parse_whole_integer(
                                raw_value,
                                f"{name}.csv line {line_number} column {column}",
                            )
                        )
                    else:
                        converted.append(raw_value)
                row = tuple(converted)
                key = tuple(row[position] for position in pk_positions)
                if key in seen_keys:
                    raise RuntimeError(f"{name}.csv line {line_number} has duplicate primary key {key}")
                seen_keys.add(key)
                rows.append(row)
        csv_rows[name] = rows
        for column, count in decimal_text_counts.items():
            if count:
                format_notes.append(
                    f"Format note: {name}.{column} has {count} decimal-formatted integer values in CSV; "
                    "loaded as exact integers only after checking fractional part is zero (CSV unchanged)."
                )

    return csv_rows, format_notes


def verify_table_columns(cursor, table, expected_columns):
    cursor.execute(
        """
        SELECT column_name
        FROM information_schema.columns
        WHERE table_schema = current_schema() AND table_name = %s
        """,
        (table,),
    )
    db_columns = [row[0] for row in cursor.fetchall()]
    if len(db_columns) != len(expected_columns) or set(db_columns) != set(expected_columns):
        raise RuntimeError(
            f"{table}: existing database columns {sorted(db_columns)} disagree with "
            f"expected columns {sorted(expected_columns)}"
        )


def load_table(cursor, spec, rows):
    name = spec["name"]
    columns = spec["columns"]
    target = quote_identifier(name)
    temp_table = quote_identifier(f"tmp_load_{name}")
    cols_sql = ", ".join(quote_identifier(column) for column in columns)
    pk_sql = ", ".join(quote_identifier(column) for column in spec["primary_key"])

    cursor.execute(f"CREATE TEMP TABLE {temp_table} (LIKE {target}) ON COMMIT DROP")
    cursor.execute(f"ALTER TABLE {temp_table} ADD PRIMARY KEY ({pk_sql})")
    if rows:
        execute_values(
            cursor,
            f"INSERT INTO {temp_table} ({cols_sql}) VALUES %s",
            rows,
            page_size=1000,
        )

    cursor.execute(
        f"INSERT INTO {target} ({cols_sql}) SELECT {cols_sql} FROM {temp_table} "
        f"WHERE TRUE ON CONFLICT ({pk_sql}) DO NOTHING"
    )
    inserted_count = cursor.rowcount

    cursor.execute(
        f"SELECT COUNT(*) FROM ("
        f"SELECT {cols_sql} FROM {temp_table} EXCEPT SELECT {cols_sql} FROM {target}"
        f") AS unmatched"
    )
    conflicting_count = cursor.fetchone()[0]
    if conflicting_count:
        raise RuntimeError(
            f"{name}: {conflicting_count} CSV row(s) conflict with different values already in "
            "PostgreSQL for the same primary key. Rolled back without overwriting them."
        )

    cursor.execute(f"SELECT COUNT(*) FROM {target}")
    db_count = cursor.fetchone()[0]
    csv_count = len(rows)
    if db_count != csv_count:
        raise RuntimeError(
            f"{name}: row count mismatch after load (CSV={csv_count}, database={db_count}). "
            "PostgreSQL contains rows outside the CSV. Rolled back."
        )

    if spec["serial"]:
        serial_column = quote_identifier(spec["serial"])
        cursor.execute(
            f"SELECT setval("
            f"pg_get_serial_sequence(%s, %s), "
            f"COALESCE(MAX({serial_column}), 1), "
            f"MAX({serial_column}) IS NOT NULL"
            f") FROM {target}",
            (name, spec["serial"]),
        )

    cursor.execute(f"DROP TABLE {temp_table}")
    return (name, csv_count, db_count, inserted_count)


def verify_cross_table_rules(cursor):
    for label, query in CROSS_TABLE_CHECKS:
        cursor.execute(query)
        violations = cursor.fetchone()[0]
        if violations:
            raise RuntimeError(f"{label}: {violations} violating group(s) found. Rolled back.")


def main():
    csv_rows, format_notes = read_csv_files()
    settings = get_connection_settings()
    connection = None
    report = []

    try:
        connection = psycopg2.connect(**settings)
        with connection.cursor() as cursor:
            cursor.execute("SET LOCAL TIME ZONE 'UTC'")
            for spec in TABLE_SPECS:
                name = spec["name"]
                schema_sql = (SCHEMA_DIR / f"{name}.sql").read_text(encoding="utf-8")
                cursor.execute(schema_sql)
                verify_table_columns(cursor, name, spec["columns"])
                report.append(load_table(cursor, spec, csv_rows[name]))
            verify_cross_table_rules(cursor)
        connection.commit()
    except Exception:
        if connection is not None:
            connection.rollback()
        raise
    finally:
        if connection is not None:
            connection.close()

    for note in format_notes:
        print(note)
    print(f"{'Table':30s} {'CSV rows':>10s} {'DB rows':>10s} {'Inserted':>10s}")
    print("-" * 64)
    for name, csv_count, db_count, inserted_count in report:
        print(f"{name:30s} {csv_count:10d} {db_count:10d} {inserted_count:10d}")
    print("-" * 64)
    print(
        f"{'Total':30s} "
        f"{sum(row[1] for row in report):10d} "
        f"{sum(row[2] for row in report):10d} "
        f"{sum(row[3] for row in report):10d}"
    )
    print("All row counts match CSV files. Ledger and demand reconciliation checks passed.")


if __name__ == "__main__":
    main()
