"""Check that the shoptr database is reachable."""

import logging
from contextlib import closing

from shoptr.db import get_connection

logger = logging.getLogger(__name__)


def get_db_version() -> int:
    """Return how many rows dbo.customer has."""
    with closing(get_connection()) as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT @@VERSION")
        return cursor.fetchone()[0]


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    logger.info("DB Version: %s", get_db_version())
