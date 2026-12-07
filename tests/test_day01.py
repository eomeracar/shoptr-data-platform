import pytest

from exercises.day01 import (
    count_by_status,
    most_expensive_order,
    orders_in_city,
    total_revenue,
)

total_revenue_expected = 1781
count_by_status_expected = {"canceled": 1, "shipped": 1, "delivered": 1, "invoiced": 2}
most_expensive_order_expected = {
    "order_id": 5,
    "status": "invoiced",
    "price": 956,
    "customer_city": "İzmir",
}
orders_ids_in_city_expected = [4, 5]


@pytest.fixture
def sample_orders():
    return [
        {
            "order_id": 1,
            "status": "canceled",
            "price": 251,
            "customer_city": "İstanbul",
        },
        {"order_id": 2, "status": "shipped", "price": 23, "customer_city": "Ankara"},
        {"order_id": 3, "status": "delivered", "price": 679, "customer_city": "Adana"},
        {"order_id": 4, "status": "invoiced", "price": 123, "customer_city": "İzmir"},
        {"order_id": 5, "status": "invoiced", "price": 956, "customer_city": "İzmir"},
    ]


def test_total_revenue(sample_orders) -> None:
    assert total_revenue(sample_orders) == total_revenue_expected


def test_count_by_status(sample_orders) -> None:
    assert count_by_status(sample_orders) == count_by_status_expected


def test_most_expensive_order(sample_orders) -> None:
    assert most_expensive_order(sample_orders) == most_expensive_order_expected


def test_orders_in_city(sample_orders) -> None:
    assert orders_in_city(sample_orders, "İzmir") == orders_ids_in_city_expected
