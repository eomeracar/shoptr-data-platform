"""Load the Olist CSV files into the ShopTR_OLTP database.

Run: python -m shoptr.load_oltp [--force]
Rules: DL-003 (source kept as-is, names, types) and the data dictionary (DD).
"""

import argparse
import logging
import os
import time
from collections.abc import Sequence
from contextlib import closing
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import pandas as pd
import pyodbc
from dotenv import load_dotenv

from shoptr.db import get_connection

logger = logging.getLogger(__name__)

TIMESTAMP_FORMAT = "%Y-%m-%d %H:%M:%S"
DEFAULT_DATA_DIR = "data/olist"
BATCH_SIZE = 50_000


@dataclass(frozen=True)
class TableSpec:
    """How one CSV file maps to one OLTP table."""

    table: str
    csv_file: str
    expected_rows: int
    parents: tuple[str, ...] = ()
    renames: dict[str, str] = field(default_factory=dict)
    int_columns: tuple[str, ...] = ()
    decimal_columns: dict[str, int] = field(default_factory=dict)
    timestamp_columns: tuple[str, ...] = ()


# Load order: every table comes after the tables its foreign keys point to.
# Expected row counts come from the data dictionary (DD, section 1).
TABLES: tuple[TableSpec, ...] = (
    TableSpec("customers", "olist_customers_dataset.csv", 99_441),
    TableSpec("sellers", "olist_sellers_dataset.csv", 3_095),
    TableSpec(
        "product_category_name_translation",
        "product_category_name_translation.csv",
        71,
    ),
    TableSpec(
        "products",
        "olist_products_dataset.csv",
        32_951,
        renames={
            "product_name_lenght": "product_name_length",
            "product_description_lenght": "product_description_length",
        },
        int_columns=(
            "product_name_length",
            "product_description_length",
            "product_photos_qty",
            "product_weight_g",
            "product_length_cm",
            "product_height_cm",
            "product_width_cm",
        ),
    ),
    TableSpec(
        "geolocation",
        "olist_geolocation_dataset.csv",
        1_000_163,
        decimal_columns={"geolocation_lat": 6, "geolocation_lng": 6},
    ),
    TableSpec(
        "orders",
        "olist_orders_dataset.csv",
        99_441,
        parents=("customers",),
        timestamp_columns=(
            "order_purchase_timestamp",
            "order_approved_at",
            "order_delivered_carrier_date",
            "order_delivered_customer_date",
            "order_estimated_delivery_date",
        ),
    ),
    TableSpec(
        "order_items",
        "olist_order_items_dataset.csv",
        112_650,
        parents=("orders", "products", "sellers"),
        int_columns=("order_item_id",),
        decimal_columns={"price": 2, "freight_value": 2},
        timestamp_columns=("shipping_limit_date",),
    ),
    TableSpec(
        "order_payments",
        "olist_order_payments_dataset.csv",
        103_886,
        parents=("orders",),
        int_columns=("payment_sequential", "payment_installments"),
        decimal_columns={"payment_value": 2},
    ),
    TableSpec(
        "order_reviews",
        "olist_order_reviews_dataset.csv",
        99_224,
        parents=("orders",),
        int_columns=("review_score",),
        timestamp_columns=("review_creation_date", "review_answer_timestamp"),
    ),
)


def delete_order(tables: Sequence[TableSpec]) -> list[str]:
    """Return table names in delete order: children first (reverse load order)."""
    return [spec.table for spec in reversed(tables)]


def read_csv(spec: TableSpec, data_dir: Path) -> pd.DataFrame:
    """Read a CSV with every column as text, so codes keep leading zeros (DD-I2)."""
    return pd.read_csv(data_dir / spec.csv_file, dtype=str)


def prepare_frame(df: pd.DataFrame, spec: TableSpec) -> pd.DataFrame:
    """Rename columns and convert numbers and timestamps to their OLTP types."""
    df = df.rename(columns=spec.renames)
    for column in spec.int_columns:
        df[column] = pd.to_numeric(df[column]).astype("Int64")
    for column, scale in spec.decimal_columns.items():
        df[column] = pd.to_numeric(df[column]).round(scale)
    for column in spec.timestamp_columns:
        df[column] = pd.to_datetime(df[column], format=TIMESTAMP_FORMAT)
    return df


def to_rows(df: pd.DataFrame) -> list[tuple[Any, ...]]:
    """Return the rows as tuples of Python values, with every missing value as None."""
    as_objects = df.astype(object).where(df.notna(), None)
    return list(as_objects.itertuples(index=False, name=None))


def build_insert_sql(table: str, columns: Sequence[str]) -> str:
    """Return a parameterized INSERT with an explicit column list."""
    column_list = ", ".join(columns)
    placeholders = ", ".join("?" for _ in columns)
    return f"INSERT INTO dbo.{table} ({column_list}) VALUES ({placeholders});"


def find_count_mismatches(
    actual: dict[str, int], expected: dict[str, int]
) -> dict[str, tuple[int, int]]:
    """Return {table: (actual, expected)} for every table whose counts differ."""
    return {
        table: (actual.get(table, 0), expected_count)
        for table, expected_count in expected.items()
        if actual.get(table, 0) != expected_count
    }


def expected_counts(tables: Sequence[TableSpec]) -> dict[str, int]:
    """Return {table: expected row count} from the table specs."""
    return {spec.table: spec.expected_rows for spec in tables}


def count_rows(cursor: pyodbc.Cursor, tables: Sequence[TableSpec]) -> dict[str, int]:
    """Return {table: current row count} from the database."""
    counts = {}
    for spec in tables:
        cursor.execute(f"SELECT COUNT_BIG(*) FROM dbo.{spec.table};")
        counts[spec.table] = int(cursor.fetchone()[0])
    return counts


def delete_all(cursor: pyodbc.Cursor, tables: Sequence[TableSpec]) -> None:
    """Delete all rows, children first, so no foreign key is violated."""
    for table in delete_order(tables):
        cursor.execute(f"DELETE FROM dbo.{table};")
        logger.info("Deleted dbo.%s", table)


def insert_table(cursor: pyodbc.Cursor, spec: TableSpec, data_dir: Path) -> int:
    """Read, prepare and insert one table in batches; return the rows inserted."""
    started = time.perf_counter()
    df = prepare_frame(read_csv(spec, data_dir), spec)
    sql = build_insert_sql(spec.table, list(df.columns))
    rows = to_rows(df)
    for start in range(0, len(rows), BATCH_SIZE):
        cursor.executemany(sql, rows[start : start + BATCH_SIZE])
    logger.info(
        "Loaded dbo.%s: %d rows in %.1f s",
        spec.table,
        len(rows),
        time.perf_counter() - started,
    )
    return len(rows)


def load_all(conn: pyodbc.Connection, data_dir: Path) -> None:
    """Delete and reload every table in one transaction; roll back on any error."""
    cursor = conn.cursor()
    cursor.fast_executemany = True
    step: str = "delete"
    try:
        delete_all(cursor, TABLES)
        for spec in TABLES:
            step = spec.table
            insert_table(cursor, spec, data_dir)
        conn.commit()
    except Exception:
        conn.rollback()
        logger.exception("Load failed at %s; all changes rolled back", step)
        raise


def check_counts(conn: pyodbc.Connection) -> dict[str, tuple[int, int]]:
    """Return the tables whose row counts differ from the expected counts."""
    actual = count_rows(conn.cursor(), TABLES)
    return find_count_mismatches(actual, expected_counts(TABLES))


def run(data_dir: Path, force: bool) -> int:
    """Load the OLTP tables unless they are already loaded; return an exit code."""
    with closing(get_connection()) as conn:
        if not force and not check_counts(conn):
            logger.info(
                "All tables already have the expected row counts; nothing to do"
            )
            return 0
        started = time.perf_counter()
        load_all(conn, data_dir)
        logger.info("Load finished in %.1f s", time.perf_counter() - started)
        actual = count_rows(conn.cursor(), TABLES)
    rows = summarize_counts(actual, expected_counts(TABLES))
    log_count_summary(rows)
    if any(status == "MISMATCH" for _, _, _, status in rows):
        logger.error("Row count check failed; see summary above")
        return 1
    return 0


def summarize_counts(
    actual: dict[str, int], expected: dict[str, int]
) -> list[tuple[str, int, int, str]]:
    """Return (table, expected, actual, status) for every expected table."""
    rows = []
    for table, expected_count in expected.items():
        actual_count = actual.get(table, 0)
        status = "OK" if actual_count == expected_count else "MISMATCH"
        rows.append((table, expected_count, actual_count, status))
    return rows


def log_count_summary(rows: list[tuple[str, int, int, str]]) -> None:
    """Log one line per table: name, expected rows, actual rows, status."""
    logger.info(f"{'table':<34}{'expected':>12}{'actual':>12}{'  status':<8}")
    for table, expected, actual, status in rows:
        logger.info(f"{table:<34}{expected:>12,}{actual:>12,}  {status:<8}")


def main() -> int:
    """Parse arguments, configure logging and run the load."""
    parser = argparse.ArgumentParser(
        description="Load the Olist CSVs into ShopTR_OLTP."
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="reload even if the row counts already match",
    )
    args = parser.parse_args()
    logging.basicConfig(
        level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s"
    )
    load_dotenv()
    data_dir = Path(os.environ.get("SHOPTR_OLIST_DATA_DIR", DEFAULT_DATA_DIR))
    return run(data_dir, args.force)


if __name__ == "__main__":
    raise SystemExit(main())
