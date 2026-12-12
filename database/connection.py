import sqlite3
from pathlib import Path

# Project root directory.
BASE_DIR = Path(__file__).resolve().parent.parent

# Database file location.
DATABASE_PATH = BASE_DIR / "data" / "x_triad.db"

# SQL schema location.
SCHEMA_PATH = BASE_DIR / "database" / "schema.sql"


def get_connection():
    """
    Creates and returns a SQLite database connection.
    """

    DATABASE_PATH.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    connection = sqlite3.connect(DATABASE_PATH)

    connection.row_factory = sqlite3.Row

    return connection


def initialize_database():
    """
    Initializes the database using schema.sql.
    """

    with get_connection() as connection:

        with open(SCHEMA_PATH, "r", encoding="utf-8") as schema_file:

            schema = schema_file.read()

        connection.executescript(schema)
