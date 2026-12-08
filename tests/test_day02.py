import pytest

from exercises.day02 import count_customers_per_state, to_rows


@pytest.fixture
def sample_customers() -> list[dict]:
    return [
        {
            "customer_id": "1",
            "customer_state": "SP",
        },
        {"customer_id": "2", "customer_state": "RJ"},
        {"customer_id": "3", "customer_state": "MG"},
        {"customer_id": "4", "customer_state": "SP"},
        {"customer_id": "5", "customer_state": "RJ"},
    ]


def test_count_customers_per_state(sample_customers) -> None:
    result = count_customers_per_state(sample_customers)
    expected = {"SP": 2, "RJ": 2, "MG": 1}
    assert result == expected


def test_count_customers_per_state_empty() -> None:
    result = count_customers_per_state([])
    expected = {}
    assert result == expected


def test_to_rows() -> None:
    result = to_rows({"SP": 2, "MG": 1})
    expected = [
        {"state": "SP", "customer_count": 2},
        {"state": "MG", "customer_count": 1},
    ]
    assert result == expected
