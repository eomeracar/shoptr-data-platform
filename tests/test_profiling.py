from pathlib import Path

import pytest

from shoptr.profiling import (
    count_distinct,
    count_duplicate_keys,
    count_nulls_where,
    count_orphan_keys,
    count_rows_outside_ranges,
    count_value,
    count_values_below,
    count_values_with_length,
    find_orphan_values,
    profile_table,
)


@pytest.fixture
def sample_order_items(tmp_path: Path):
    csv_file = tmp_path / "order_items.csv"
    csv_file.write_text(
        "order_id,order_item_id\n1,2\n2,3\n2,4\n",
        encoding="utf-8",
    )
    return csv_file


@pytest.fixture
def sample_customers(tmp_path: Path):
    csv_file = tmp_path / "customer.csv"
    csv_file.write_text(
        "customer_id,name\n1,Ömer\n2,Ahmet\n3,Mahmut\n",
        encoding="utf-8",
    )
    return csv_file


@pytest.fixture
def sample_orders(tmp_path: Path):
    csv_file = tmp_path / "order.csv"
    csv_file.write_text(
        "order_id,customer_id\n1,1\n2,2\n3,3\n4,4\n",
        encoding="utf-8",
    )
    return csv_file


@pytest.fixture
def sample_orders_with_null(tmp_path: Path):
    csv_file = tmp_path / "sample_orders_with_null.csv"
    csv_file.write_text(
        "order_id,customer_id\n1,1\n2,2\n3,3\n4,\n5,9\n",
        encoding="utf-8",
    )
    return csv_file


@pytest.fixture
def sample_pets(tmp_path: Path) -> Path:
    csv_file = tmp_path / "pets.csv"
    csv_file.write_text(
        "customer_id,city\n1,istanbul\n2,\n3,istanbul\n",
        encoding="utf-8",
    )
    return csv_file


@pytest.fixture
def sample_zip_codes(tmp_path: Path) -> Path:
    csv_file = tmp_path / "zip_codes.csv"
    csv_file.write_text(
        "zip_code\n00145\n2134\n34567\n",
        encoding="utf-8",
    )
    return csv_file


@pytest.fixture
def sample_below_zip_codes(tmp_path: Path) -> Path:
    csv_file = tmp_path / "zip_below_codes.csv"
    csv_file.write_text(
        "zip_code\n01310\n10000\n34567\n",
        encoding="utf-8",
    )
    return csv_file


@pytest.fixture
def sample_orders_with_status(tmp_path: Path) -> Path:
    csv_file = tmp_path / "orders_status.csv"
    csv_file.write_text(
        "order_id,order_status,order_delivered_customer_date\n"
        "1,delivered,\n"  # A: delivered, date null -> counted
        "2,delivered,2018-01-05\n"  # B: delivered, date set  -> not counted
        "3,shipped,\n",  # C: not delivered, null  -> not counted
        encoding="utf-8",
    )
    return csv_file


@pytest.fixture
def sample_products(tmp_path: Path) -> Path:
    csv_file = tmp_path / "products.csv"
    csv_file.write_text(
        "product_id,product_category_name\n"
        "1,toys\n"  # in translation -> not an orphan
        "2,zebra_gear\n"  # orphan
        "3,audio\n"  # orphan
        "4,zebra_gear\n"  # same orphan again -> listed once
        "5,\n",  # null -> ignored
        encoding="utf-8",
    )
    return csv_file


@pytest.fixture
def sample_translation(tmp_path: Path) -> Path:
    csv_file = tmp_path / "translation.csv"
    csv_file.write_text(
        "product_category_name,product_category_name_english\ntoys,toys\n",
        encoding="utf-8",
    )
    return csv_file


@pytest.fixture
def sample_cities(tmp_path: Path) -> Path:
    csv_file = tmp_path / "cities.csv"
    csv_file.write_text(
        "zip_code,city\n"
        "01310,sao paulo\n"
        "01311,são paulo\n"
        "01312,sao paulo\n"
        "20000,rio de janeiro\n",
        encoding="utf-8",
    )
    return csv_file


def test_profile_table(tmp_path: Path) -> None:
    csv_file = tmp_path / "students.csv"
    csv_file.write_text(
        "name,score\nAli,80\nAyse,\nMehmet,60\n",
        encoding="utf-8",
    )
    result = profile_table(csv_file)
    assert result == {
        "table": "students",
        "row_count": 3,
        "columns": [
            {"name": "name", "dtype": "str", "null_count": 0, "is_unique": True},
            {"name": "score", "dtype": "float64", "null_count": 1, "is_unique": True},
        ],
    }


def test_is_unique_false_for_duplicates(tmp_path: Path) -> None:
    csv_file = tmp_path / "students2.csv"
    csv_file.write_text(
        "name,score,gender\nAli,80,Male\nAyse,,Female\nMehmet,60,Male\n",
        encoding="utf-8",
    )
    result = profile_table(csv_file)
    assert result == {
        "table": "students2",
        "row_count": 3,
        "columns": [
            {"name": "name", "dtype": "str", "null_count": 0, "is_unique": True},
            {"name": "score", "dtype": "float64", "null_count": 1, "is_unique": True},
            {"name": "gender", "dtype": "str", "null_count": 0, "is_unique": False},
        ],
    }


def test_count_duplicate_keys_returns_count_for_single_column(
    sample_order_items: Path,
) -> None:
    result = count_duplicate_keys(sample_order_items, ["order_id"])
    assert result == 1


def test_count_duplicate_keys_returns_zero_for_composite_key(
    sample_order_items: Path,
) -> None:
    result = count_duplicate_keys(sample_order_items, ["order_id", "order_item_id"])
    assert result == 0


def test_count_orphan_key(sample_customers: Path, sample_orders: Path) -> None:
    result = count_orphan_keys(
        sample_orders, "customer_id", sample_customers, "customer_id"
    )
    assert result == 1


def test_count_orphan_key_without_null(
    sample_customers: Path, sample_orders_with_null: Path
) -> None:
    result = count_orphan_keys(
        sample_orders_with_null, "customer_id", sample_customers, "customer_id"
    )
    assert result == 1


def test_count_distinct_ignores_duplicates_and_nulls(sample_pets: Path) -> None:
    assert count_distinct(sample_pets, "city") == 1


def test_count_values_with_length_keeps_leading_zeros(sample_zip_codes: Path) -> None:
    assert count_values_with_length(sample_zip_codes, "zip_code", 5) == 2


def test_count_values_below_excludes_limit(sample_below_zip_codes: Path) -> None:
    assert count_values_below(sample_below_zip_codes, "zip_code", 10000) == 1


def test_count_nulls_where_counts_only_filtered_rows(
    sample_orders_with_status: Path,
) -> None:
    result = count_nulls_where(
        sample_orders_with_status,
        "order_status",
        "delivered",
        "order_delivered_customer_date",
    )
    assert result == 1


def test_find_orphan_values_returns_distinct_sorted(
    sample_products: Path, sample_translation: Path
) -> None:
    result = find_orphan_values(
        sample_products,
        "product_category_name",
        sample_translation,
        "product_category_name",
    )
    assert result == ["audio", "zebra_gear"]


def test_count_value_treats_accents_as_different(sample_cities: Path) -> None:
    assert count_value(sample_cities, "city", "sao paulo") == 2
    assert count_value(sample_cities, "city", "são paulo") == 1


def test_count_value_matches_numbers(sample_order_items: Path) -> None:
    assert count_value(sample_order_items, "order_item_id", 3) == 1


@pytest.fixture
def sample_points(tmp_path: Path) -> Path:
    csv_file = tmp_path / "points.csv"
    csv_file.write_text(
        "lat,lng\n"
        "10,20\n"  # inside both ranges -> not counted
        "50,20\n"  # lat outside -> counted
        "10,99\n"  # lng outside -> counted
        "50,99\n"  # both outside -> counted once
        "0,30\n"  # on the bounds -> not counted
        ",20\n",  # null lat -> not counted
        encoding="utf-8",
    )
    return csv_file


def test_count_rows_outside_ranges_counts_each_row_once(sample_points: Path) -> None:
    result = count_rows_outside_ranges(sample_points, {"lat": (0, 40), "lng": (0, 30)})
    assert result == 3
