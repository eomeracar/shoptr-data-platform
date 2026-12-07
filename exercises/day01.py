ORDERS  = [
    {"order_id": 1, "status": "canceled", "price": 201, "customer_city": "New York"},
    {"order_id": 2, "status": "shipped", "price": 150, "customer_city": "Los Angeles"},
    {"order_id": 3, "status": "delivered", "price": 300, "customer_city": "sao paulo"},
    {"order_id": 4, "status": "invoiced", "price": 230, "customer_city": "sao paulo"},
    {"order_id": 5, "status": "invoiced", "price": 643, "customer_city": "Chicago"}]

def total_revenue(orders:list[dict]):
    """Calculates the total revenue from the orders(shipped, delivered, invoiced)"""
    total:float = 0
    for order in orders:
        if order["status"] not in ["canceled"]:
            total += order["price"]
    return total

# print(total_revenue(ORDERS))


def count_by_status(orders:list[dict]):
    """Counts the number of orders by their status"""
    status_count:dict = {}
    for order in orders:
        status = order["status"]
        if status in status_count:
            status_count[status] += 1
        else:
            status_count[status] = 1
    return status_count

# print(count_by_status(ORDERS))

def most_expensive_order(orders:list[dict]):
    """Finds the most expensive order"""
    if not orders:
        return None
    max_price:dict = max(ORDERS, key=lambda order: order["price"])
    return max_price

# print(most_expensive_order(ORDERS))


def orders_in_city(orders:list[dict]):
    """Counts the number of orders by customer city"""
    city_count:dict = {}
    for order in orders:
        city = order["customer_city"]
        if city in city_count:
            city_count[city] += 1
        else:
            city_count[city] = 1
    return city_count

# print(orders_in_city(ORDERS))

