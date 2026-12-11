from contextlib import closing

import pytest

from shoptr.db import get_connection, get_required_env


def test_get_required_env_returns_value(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("SHOPTR_OLTP_DB_NAME", "ShopTR_OLTP")
    assert get_required_env("SHOPTR_OLTP_DB_NAME") == "ShopTR_OLTP"


def test_get_required_env_raises_when_missing(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("SHOPTR_OLTP_DB_NAME", raising=False)
    with pytest.raises(RuntimeError, match="SHOPTR_OLTP_DB_NAME"):
        get_required_env("SHOPTR_OLTP_DB_NAME")


EXPECTED_TABLES = {
    "customers",
    "geolocation",
    "order_items",
    "order_payments",
    "order_reviews",
    "orders",
    "product_category_name_translation",
    "products",
    "sellers",
}


def test_library_tables_exist() -> None:
    with closing(get_connection()) as conn:
        cursor = conn.cursor()
        cursor.execute(
            "SELECT t.name FROM sys.tables AS t "
            "WHERE t.schema_id = SCHEMA_ID(N'dbo');"
        )
        actual = {row[0] for row in cursor.fetchall()}
    assert actual == EXPECTED_TABLES
