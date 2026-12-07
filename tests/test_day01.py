from exercises.day01 import (
    total_revenue,
    count_by_status,
    most_expensive_order,
    orders_in_city
)
test_order  = [
    {"order_id": 1, "status": "canceled", "price": 251, "customer_city": "İstanbul"},
    {"order_id": 2, "status": "shipped", "price": 23, "customer_city": "Ankara"},
    {"order_id": 3, "status": "delivered", "price": 679, "customer_city": "Adana"},
    {"order_id": 4, "status": "invoiced", "price": 123, "customer_city": "İzmir"},
    {"order_id": 5, "status": "invoiced", "price": 956, "customer_city": "İzmir"}]


total_revenue_expected = 1781
count_by_status_expected = {'canceled': 1, 'shipped': 1, 'delivered': 1, 'invoiced': 2}
most_expensive_order_expected = {"order_id": 5, "status": "invoiced", "price": 956, "customer_city": "İzmir"}
orders_in_city_expected = {'İstanbul': 1, 'Ankara': 1,  'Adana': 1, 'İzmir': 2}



if total_revenue(test_order) == total_revenue_expected:
    print("total_revenue test passed")

if count_by_status(test_order) == count_by_status_expected: 
    print("count_by_status test passed")

if most_expensive_order(test_order) == most_expensive_order_expected:
    print("most_expensive_order test passed")

if orders_in_city(test_order) == orders_in_city_expected:
    print("orders_in_city test passed")

