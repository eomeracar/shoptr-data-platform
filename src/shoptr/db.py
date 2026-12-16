import os

import pyodbc
from dotenv import load_dotenv


def get_required_env(name: str) -> str:
    """Return the value of environment variable name, or raise if it is missing."""
    value = os.environ.get(name)
    if not value:
        raise RuntimeError(f"Missing environment variable: {name}")
    return value


def build_connection_string() -> str:
    """Build the ODBC connection string from SHOPTR_OLTP_DB_* environment variables."""
    # Read each setting; a missing one stops here with a clear error.
    driver = get_required_env("SHOPTR_OLTP_DB_DRIVER")
    server = get_required_env("SHOPTR_OLTP_DB_SERVER")
    database = get_required_env("SHOPTR_OLTP_DB_NAME")
    trusted = get_required_env("SHOPTR_OLTP_DB_TRUSTED_CONNECTION")
    trust_cert = get_required_env("SHOPTR_OLTP_DB_TRUST_SERVER_CERTIFICATE")

    # Glue "KEY=value;" parts together. The driver name has spaces,
    # so it goes inside curly braces.
    return (
        f"DRIVER={{{driver}}};"
        f"SERVER={server};"
        f"DATABASE={database};"
        f"Trusted_Connection={trusted};"
        f"TrustServerCertificate={trust_cert};"
    )


def get_connection() -> pyodbc.Connection:
    """Open and return a connection to the shoptr database."""
    load_dotenv()  # read .env here, when called; not at import time
    return pyodbc.connect(build_connection_string())
