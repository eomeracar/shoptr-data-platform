from dataclasses import FrozenInstanceError
from datetime import datetime
from decimal import Decimal

import pytest

from shoptr.simulator.models import Customer, Order, OrderItem

PURCHASED_AT = datetime(2026, 12, 16, 10, 0)
ESTIMATED_DELIVERY = datetime(2027, 1, 9, 0, 0)


def make_customer(customer_id: str = "c" * 32) -> Customer:
    """Build a valid Customer with realistic Olist-shaped values."""
    return Customer(
        customer_id=customer_id,
        customer_unique_id="u" * 32,
        customer_zip_code_prefix="01310",
        customer_city="sao paulo",
        customer_state="SP",
    )


def make_order(order_id: str = "o" * 32, order_status: str = "created") -> Order:
    """Build a new Order with no items or payments yet."""
    return Order(
        order_id=order_id,
        customer=make_customer(),
        order_status=order_status,
        order_purchase_timestamp=PURCHASED_AT,
        order_estimated_delivery_date=ESTIMATED_DELIVERY,
    )


def make_item(order_id: str, order_item_id: int = 1) -> OrderItem:
    """Build a valid OrderItem for the given order."""
    return OrderItem(
        order_id=order_id,
        order_item_id=order_item_id,
        product_id="p" * 32,
        seller_id="s" * 32,
        shipping_limit_date=PURCHASED_AT,
        price=Decimal("49.90"),
        freight_value=Decimal("12.50"),
    )


def test_customer_is_immutable() -> None:
    """Changing a field of a frozen Customer raises an error."""
    customer = make_customer()

    with pytest.raises(FrozenInstanceError):
        customer.customer_city = "rio de janeiro"


def test_orders_do_not_share_item_lists() -> None:
    """Adding an item to one order does not change another order."""
    first = make_order("1" * 32)
    second = make_order("2" * 32)

    first.order_items.append(make_item(first.order_id))

    assert len(first.order_items) == 1
    assert second.order_items == []


def test_items_total_sums_price_and_freight() -> None:
    """Two items of 49.90 + 12.50 each give 124.80."""
    order = make_order()
    order.order_items.append(make_item(order.order_id, order_item_id=1))
    order.order_items.append(make_item(order.order_id, order_item_id=2))

    assert order.items_total() == Decimal("124.80")


def test_items_total_of_empty_order_is_decimal_zero() -> None:
    """An order without items totals Decimal 0, not int 0."""
    total = make_order().items_total()

    assert total == Decimal(0)
    assert isinstance(total, Decimal)


def test_unknown_order_status_is_rejected() -> None:
    """An Order with a order_status outside ORDER_STATUSES cannot be created."""
    with pytest.raises(ValueError, match="unknown order status"):
        make_order(order_status="cancelled")
