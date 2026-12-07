ORDERS = [
    {"order_id": 1, "status": "canceled", "price": 201, "customer_city": "New York"},
    {"order_id": 2, "status": "shipped", "price": 150, "customer_city": "Los Angeles"},
    {"order_id": 3, "status": "delivered", "price": 300, "customer_city": "sao paulo"},
    {"order_id": 4, "status": "invoiced", "price": 230, "customer_city": "sao paulo"},
    {"order_id": 5, "status": "invoiced", "price": 643, "customer_city": "Chicago"},
]


def total_revenue(orders: list[dict]) -> float:
    """Calculates the total revenue from the orders(shipped, delivered, invoiced)"""
    return sum(
        [order["price"] for order in orders if order["status"] not in ["canceled"]]
    )


def count_by_status(orders: list[dict]) -> dict[str, int]:
    """Counts the number of orders by their status"""
    status_count: dict = {}
    for order in orders:
        status = order["status"]
        if status in status_count:
            status_count[status] += 1
        else:
            status_count[status] = 1
    return status_count


def most_expensive_order(orders: list[dict]) -> dict:
    """Finds the most expensive order"""
    if not orders:
        return None
    max_price: dict = max(orders, key=lambda order: order["price"])
    return max_price


def orders_in_city(orders: list[dict], city: str) -> list[int]:
    """Order IDs of a city"""
    return [order["order_id"] for order in orders if city == order["customer_city"]]
