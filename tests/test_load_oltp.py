from datetime import datetime
from pathlib import Path

import pandas as pd
import pytest

from shoptr.load_oltp import (
    TABLES,
    TableSpec,
    build_insert_sql,
    delete_order,
    find_count_mismatches,
    prepare_frame,
    read_csv,
    to_rows,
)


@pytest.fixture
def places_spec() -> TableSpec:
    return TableSpec(
        table="places",
        csv_file="places.csv",
        expected_rows=3,
        renames={"heigth_m": "height_m"},
        int_columns=("height_m",),
        decimal_columns={"lat": 6},
        timestamp_columns=("visited_at",),
    )


@pytest.fixture
def places_csv(tmp_path: Path) -> Path:
    (tmp_path / "places.csv").write_text(
        "zip,heigth_m,lat,visited_at\n"
        "01310,12,-23.5505199999999,2017-10-02 10:56:33\n"
        "34000,,,\n"  # empty values -> None
        "00145,7,41.0082,2018-01-01 00:00:00\n",
        encoding="utf-8",
    )
    return tmp_path


def test_zip_codes_stay_text(places_spec: TableSpec, places_csv: Path) -> None:
    df = read_csv(places_spec, places_csv)
    assert list(df["zip"]) == ["01310", "34000", "00145"]


def test_prepare_frame_renames_misspelled_columns(
    places_spec: TableSpec, places_csv: Path
) -> None:
    df = prepare_frame(read_csv(places_spec, places_csv), places_spec)
    assert list(df.columns) == ["zip", "height_m", "lat", "visited_at"]


def test_to_rows_converts_types_and_missing_values(
    places_spec: TableSpec, places_csv: Path
) -> None:
    rows = to_rows(prepare_frame(read_csv(places_spec, places_csv), places_spec))
    assert rows[0] == ("01310", 12, -23.55052, datetime(2017, 10, 2, 10, 56, 33))
    assert rows[1] == ("34000", None, None, None)
    assert isinstance(rows[0][1], int)


def test_products_spec_maps_lenght_to_length() -> None:
    products = next(spec for spec in TABLES if spec.table == "products")
    df = pd.DataFrame(
        {"product_name_lenght": ["40"], "product_description_lenght": ["287"]}
    )
    spec = TableSpec(
        table=products.table,
        csv_file=products.csv_file,
        expected_rows=products.expected_rows,
        renames=products.renames,
    )
    renamed = prepare_frame(df, spec)
    assert list(renamed.columns) == [
        "product_name_length",
        "product_description_length",
    ]


def test_every_parent_is_loaded_before_its_children() -> None:
    position = {spec.table: index for index, spec in enumerate(TABLES)}
    for spec in TABLES:
        for parent in spec.parents:
            assert position[parent] < position[spec.table], (parent, spec.table)


def test_delete_order_is_reverse_load_order() -> None:
    assert delete_order(TABLES) == [spec.table for spec in TABLES][::-1]


def test_all_nine_tables_are_loaded_once() -> None:
    names = [spec.table for spec in TABLES]
    assert len(names) == 9
    assert len(set(names)) == 9


def test_find_count_mismatches_reports_only_differences() -> None:
    expected = {"books": 10, "members": 5, "loans": 3}
    actual = {"books": 10, "members": 4}  # loans missing -> counted as 0
    assert find_count_mismatches(actual, expected) == {
        "members": (4, 5),
        "loans": (0, 3),
    }


def test_find_count_mismatches_is_empty_when_all_match() -> None:
    assert find_count_mismatches({"books": 10}, {"books": 10}) == {}


def test_build_insert_sql_has_explicit_columns_and_schema() -> None:
    sql = build_insert_sql("books", ["book_id", "title"])
    assert sql == "INSERT INTO dbo.books (book_id, title) VALUES (?, ?);"
