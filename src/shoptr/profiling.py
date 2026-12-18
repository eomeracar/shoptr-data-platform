from pathlib import Path

import pandas as pd


def profile_table(path: Path) -> dict:
    """Return row count and per-column dtype , null count and uniqueness for a CSV file."""
    df = pd.read_csv(path)
    columns = []
    for col in df.columns:
        column_info = {
            "name": col,
            "dtype": str(df[col].dtype),
            "null_count": int(df[col].isna().sum()),
            "is_unique": df[col].is_unique,
        }
        columns.append(column_info)
    return {"table": path.stem, "row_count": len(df), "columns": columns}


def count_duplicate_keys(path: Path, key_columns: list[str]) -> int:
    """Return how many rows repeat the same values in key_columns."""
    df = pd.read_csv(path)
    return int(df.duplicated(subset=key_columns).sum())


def count_orphan_keys(
    child_path: Path, child_column: str, parent_path: Path, parent_column: str
) -> int:
    """Return how many child_column values are missing from parent_column."""
    child_data = pd.read_csv(child_path)
    parent_data = pd.read_csv(parent_path)
    child_values = child_data[child_column]
    parent_values = parent_data[parent_column]
    child_values = child_values.dropna()
    orphans = ~child_values.isin(parent_values)
    return int(orphans.sum())


def count_distinct(path: Path, column: str) -> int:
    """Return how many distinct non-null values column has in the CSV at path."""
    df = pd.read_csv(path)
    return int(df[column].nunique())


def count_values_with_length(path: Path, column: str, length: int) -> int:
    """Return how many values in column have exactly length characters."""
    df = pd.read_csv(path, dtype={column: str})
    lengths = df[column].str.len()
    n = int((length == lengths).sum())
    return n


def count_values_below(path: Path, column: str, limit: int) -> int:
    """Return how many values in column are smaller than limit."""
    df = pd.read_csv(path)
    is_below = df[column] < limit
    n = int(is_below.sum())
    return n


def count_nulls_where(
    path: Path, filter_column: str, filter_value: str, null_column: str
) -> int:
    """Return how many rows with filter_column == filter_value have a null null_column."""
    df = pd.read_csv(path)
    is_filter_value = df[filter_column] == filter_value
    is_null = df[null_column].isna()
    n = int((is_filter_value & is_null).sum())
    return n


def find_orphan_values(
    child_path: Path, child_column: str, parent_path: Path, parent_column: str
) -> list[str]:
    """Return the distinct child_column values missing from parent_column, sorted."""
    child_data = pd.read_csv(child_path)
    parent_data = pd.read_csv(parent_path)
    child_values = child_data[child_column]
    parent_values = parent_data[parent_column]
    child_values = child_values.dropna()
    orphans = ~child_values.isin(parent_values)
    orphan_values = child_values.loc[orphans]
    return sorted(orphan_values.dropna().unique())


def count_value(path: Path, column: str, value: str | int) -> int:
    """Return how many values in column are equal to value."""
    df = pd.read_csv(path)
    is_equal = df[column] == value
    n = int(is_equal.sum())
    return n


def count_rows_outside_ranges(
    path: Path, ranges: dict[str, tuple[float, float]]
) -> int:
    """Return how many rows have at least one column outside its (low, high) range.

    Bounds are inclusive; nulls do not count as outside.
    """
    df = pd.read_csv(path, usecols=list(ranges))
    is_outside = pd.Series(False, index=df.index)
    for column, (low, high) in ranges.items():
        is_outside |= (df[column] < low) | (df[column] > high)
    return int(is_outside.sum())


if __name__ == "__main__":
    for path in sorted(Path("data/olist").glob("*.csv")):
        all_profiles = profile_table(path)
        print(
            "table_name:",
            all_profiles["table"],
            "row_count:",
            all_profiles["row_count"],
        )
        for c in all_profiles["columns"]:
            print("  ", c["name"], c["dtype"], c["null_count"], c["is_unique"])
    # reviews_path = Path("data/olist/olist_order_reviews_dataset.csv")
    # print(count_duplicate_keys(reviews_path,["order_id"]))
    # print(count_duplicate_keys(reviews_path,["review_id"]))
    # print(count_duplicate_keys(reviews_path,["review_id", "order_id"]))
    olist_dir = Path("data/olist")
    customers_path = olist_dir / "olist_customers_dataset.csv"
    geolocation_path = olist_dir / "olist_geolocation_dataset.csv"
    order_items_path = olist_dir / "olist_order_items_dataset.csv"
    payments_path = olist_dir / "olist_order_payments_dataset.csv"
    reviews_path = olist_dir / "olist_order_reviews_dataset.csv"
    orders_path = olist_dir / "olist_orders_dataset.csv"
    products_path = olist_dir / "olist_products_dataset.csv"
    sellers_path = olist_dir / "olist_sellers_dataset.csv"
    translation_path = olist_dir / "product_category_name_translation.csv"
    print(
        "orders.customer_id -> customers:",
        count_orphan_keys(orders_path, "customer_id", customers_path, "customer_id"),
    )
    print(
        "order_items.order_id -> orders:",
        count_orphan_keys(order_items_path, "order_id", orders_path, "order_id"),
    )
    print(
        "order_items.product_id -> products:",
        count_orphan_keys(order_items_path, "product_id", products_path, "product_id"),
    )
    print(
        "order_items.seller_id -> sellers:",
        count_orphan_keys(order_items_path, "seller_id", sellers_path, "seller_id"),
    )
    print(
        "payments.order_id -> orders:",
        count_orphan_keys(payments_path, "order_id", orders_path, "order_id"),
    )
    print(
        "reviews.order_id -> orders:",
        count_orphan_keys(reviews_path, "order_id", orders_path, "order_id"),
    )
    print(
        "products.category -> translation:",
        count_orphan_keys(
            products_path,
            "product_category_name",
            translation_path,
            "product_category_name",
        ),
    )
    print(count_distinct(customers_path, "customer_unique_id"))
    print(count_values_with_length(customers_path, "customer_zip_code_prefix", 5))
    print(count_values_below(customers_path, "customer_zip_code_prefix", 5))
    print(
        "order_id ve payment sequential are duplicate?",
        count_duplicate_keys(payments_path, ["order_id", "payment_sequential"]),
    )
    print(
        "how many distinct geolocation zip prefix?",
        count_distinct(geolocation_path, "geolocation_zip_code_prefix"),
    )
    print(
        "how many records have zip prefix in customer and not in geolocation?",
        count_orphan_keys(
            customers_path,
            "customer_zip_code_prefix",
            geolocation_path,
            "geolocation_zip_code_prefix",
        ),
    )
    print(
        "how many records have zip prefix in seller and not in geolocation?",
        count_orphan_keys(
            sellers_path,
            "seller_zip_code_prefix",
            geolocation_path,
            "geolocation_zip_code_prefix",
        ),
    )
    geolocation = pd.read_csv("data/olist/olist_geolocation_dataset.csv")
    all_columns = list(geolocation.columns)
    print(
        "redundant rows on geolocation:",
        count_duplicate_keys(geolocation_path, all_columns),
    )
    print(
        "order status is delivered but order_delivered_customer_date is null records : ",
        count_nulls_where(
            orders_path, "order_status", "delivered", "order_delivered_customer_date"
        ),
    )
    print(
        "find orphan values for product translation:",
        find_orphan_values(
            products_path,
            "product_category_name",
            translation_path,
            "product_category_name",
        ),
    )
    print(
        "sao paulo rows:",
        count_value(geolocation_path, "geolocation_city", "sao paulo"),
    )
    print(
        "são paulo rows:",
        count_value(geolocation_path, "geolocation_city", "são paulo"),
    )
    print(
        "orders have no items: ",
        count_orphan_keys(orders_path, "order_id", order_items_path, "order_id"),
    )
    print(
        "orders have no payments: ",
        count_orphan_keys(orders_path, "order_id", payments_path, "order_id"),
    )
    print(
        "orders have no reviews: ",
        count_orphan_keys(orders_path, "order_id", reviews_path, "order_id"),
    )
    print(
        "check character length for customer_id:",
        count_values_with_length(customers_path, "customer_id", 32),
    )
    print(
        "check character length for customer_unique_id:",
        count_values_with_length(customers_path, "customer_unique_id", 32),
    )
    print(
        "geolocation rows outside Brazil (DD-I11):",
        count_rows_outside_ranges(
            geolocation_path,
            {"geolocation_lat": (-33.8, 5.3), "geolocation_lng": (-74.0, -34.7)},
        ),
    )
    print(
        "payments with 0 installments (DD-I12):",
        count_value(payments_path, "payment_installments", 0),
    )
    print(
        "payments with type not_defined (DD-I13):",
        count_value(payments_path, "payment_type", "not_defined"),
    )
