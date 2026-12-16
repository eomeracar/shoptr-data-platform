from dataclasses import dataclass, field
from datetime import datetime
from decimal import Decimal

ORDER_STATUSES = frozenset(
    {
        "created",
        "approved",
        "invoiced",
        "processing",
        "shipped",
        "delivered",
        "canceled",
        "unavailable",
    }
)


@dataclass(frozen=True)
class Customer:
    """One row of dbo.customers; a new row per order (B8)."""

    customer_id: str
    customer_unique_id: str
    customer_zip_code_prefix: str
    customer_city: str
    customer_state: str


@dataclass(frozen=True)
class OrderItem:
    """One order item of an order; one row per unit."""

    order_id: str
    order_item_id: int
    product_id: str
    seller_id: str
    shipping_limit_date: datetime
    price: Decimal
    freight_value: Decimal


@dataclass(frozen=True)
class OrderPayment:
    """Payment of an order; one row per payment."""

    order_id: str
    payment_sequential: int
    payment_type: str
    payment_installments: int
    payment_value: Decimal


@dataclass
class Order:
    """A customer's order; order items are added after it is created."""

    order_id: str
    customer: Customer
    order_status: str
    order_purchase_timestamp: datetime
    order_estimated_delivery_date: datetime
    order_approved_at: datetime | None = None
    order_delivered_carrier_date: datetime | None = None
    order_delivered_customer_date: datetime | None = None
    order_items: list[OrderItem] = field(default_factory=list)
    order_payments: list[OrderPayment] = field(default_factory=list)

    def __post_init__(self) -> None:
        """Reject an orders_status that is not in ORDER_STATUSES."""
        if self.order_status not in ORDER_STATUSES:
            raise ValueError(f"unknown order status: {self.order_status!r}")

    def items_total(self) -> Decimal:
        """Sum of price plus freight over all items; not the amount paid (B10)."""
        return sum(
            (item.price + item.freight_value for item in self.order_items),
            Decimal(0),
        )
