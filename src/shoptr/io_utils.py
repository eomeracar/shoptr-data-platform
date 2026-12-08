import csv
from pathlib import Path


def read_csv(path: Path) -> list[dict]:
    """read csv file and return a list of dictionaries"""
    with open(path, encoding="utf-8", newline="", mode="r") as f:
        data = csv.DictReader(f)
        return list(data)


def write_csv(path: Path, rows: list[dict], fieldnames: list[str]) -> None:
    """Writes given data to csv"""
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, encoding="utf-8", newline="", mode="w") as f:
        writer = csv.DictWriter(f, fieldnames)
        writer.writeheader()
        writer.writerows(rows)
