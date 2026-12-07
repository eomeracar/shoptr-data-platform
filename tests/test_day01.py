from exercises.day01 import (
    total_revenue,
    count_by_status,
    most_expensive_order,
    orders_in_city
)
ORDERS  = [
    {"order_id": 1, "status": "canceled", "price": 251, "customer_city": "İstanbul"},
    {"order_id": 2, "status": "shipped", "price": 23, "customer_city": "Ankara"},
    {"order_id": 3, "status": "delivered", "price": 679, "customer_city": "Adana"},
    {"order_id": 4, "status": "invoiced", "price": 123, "customer_city": "İzmir"},
    {"order_id": 5, "status": "invoiced", "price": 456, "customer_city": "İzmir"}]


total_revenue_expected = 1281
count_by_status_expected = {'canceled': 1, 'shipped': 1, 'delivered': 1, 'invoiced': 2}
most_expensive_order_expected = {"order_id": 3, "status": "delivered", "price": 679, "customer_city": "Adana"}
orders_in_city_expected = {'İstanbul': 1, 'Ankara': 1,  'Adana': 1, 'İzmir': 2}


if total_revenue(ORDERS) == total_revenue_expected:
    print("total_revenue test passed")

if count_by_status(ORDERS) == count_by_status_expected: 
    print("count_by_status test passed")

if most_expensive_order(ORDERS) == most_expensive_order_expected:
    print("most_expensive_order test passed")

if orders_in_city(ORDERS) == orders_in_city_expected:
    print("orders_in_city test passed")

