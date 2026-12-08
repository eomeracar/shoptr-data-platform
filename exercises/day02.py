import csv
import logging
from pathlib import Path

path = Path("data/olist/olist_customers_dataset.csv")
logger = logging.getLogger(__name__)


def read_csv(path: Path) -> list[dict]:
    """read csv file and return a list of dictionaries"""
    with open(path, encoding="utf-8", newline="", mode="r") as f:
        data = csv.DictReader(f)
        return list(data)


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


def write_csv(path: Path, rows: list[dict], fieldnames: list[str]) -> None:
    """Writes given data to csv"""
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, encoding="utf-8", newline="", mode="w") as f:
        writer = csv.DictWriter(f, fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def main() -> None:
    customer = read_csv(path)
    state_count = count_customers_per_state(customer)
    logger.info("Read %d customers", len(customer))
    writable_state_count = to_rows(state_count)
    write_csv(
        Path("data/out/test.csv"), writable_state_count, ["state", "customer_count"]
    )
    logger.info("Wrote %d rows to data/out/test.csv", len(state_count))


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    main()
