import logging
from pathlib import Path

from shoptr.io_utils import read_csv, write_csv

path = Path("data/olist/olist_customers_dataset.csv")
logger = logging.getLogger(__name__)
output_path = Path("data/out/customers_per_state.csv")


def count_customers_per_state(customers: list[dict]) -> dict[str, int]:
    """Counts the number of customers per state"""
    state_count: dict[str, int] = {}
    for customer in customers:
        state = customer["customer_state"]
        if state in state_count:
            state_count[state] += 1
        else:
            state_count[state] = 1
    return state_count


def to_rows(rows: dict[str, int]) -> list[dict]:
    """Adds state and customer_count key value and makes it list[dict]"""
    return [{"state": key, "customer_count": value} for key, value in rows.items()]


def main() -> None:
    customer = read_csv(path)
    state_count = count_customers_per_state(customer)
    logger.info("Read %d customers", len(customer))
    writable_state_count = to_rows(state_count)
    write_csv(output_path, writable_state_count, ["state", "customer_count"])
    logger.info("Wrote %d rows to %s", len(state_count), output_path)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    main()
