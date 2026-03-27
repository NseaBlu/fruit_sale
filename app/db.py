import sqlite3
from contextlib import contextmanager
from pathlib import Path


DB_PATH = Path(__file__).resolve().parent.parent / "fruit_store.db"

REQUIRED_TABLES = ["sales_records", "inventory_snapshots", "weekly_forecasts"]


@contextmanager
def get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()


def init_db():
    with get_conn() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS sales_records (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                fruit_name TEXT NOT NULL,
                quantity REAL NOT NULL CHECK(quantity >= 0),
                sale_time TEXT NOT NULL
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS inventory_snapshots (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                fruit_name TEXT NOT NULL,
                stock_now REAL NOT NULL CHECK(stock_now >= 0),
                record_time TEXT NOT NULL
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS weekly_forecasts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                fruit_name TEXT NOT NULL,
                week_start TEXT NOT NULL,
                predicted_total REAL NOT NULL,
                safety_stock REAL NOT NULL,
                recommended_stock REAL NOT NULL,
                current_stock REAL NOT NULL,
                created_at TEXT NOT NULL
            )
            """
        )


def ensure_db_ready() -> bool:
    """
    Ensure database file and tables exist.
    Returns True if a new database file was created, else False.
    """
    created_new = not DB_PATH.exists()
    init_db()
    return created_new


def get_existing_tables() -> set[str]:
    if not DB_PATH.exists():
        return set()
    with get_conn() as conn:
        rows = conn.execute(
            "SELECT name FROM sqlite_master WHERE type='table'"
        ).fetchall()
    return {str(r["name"]) for r in rows}


def get_db_status() -> dict:
    db_exists = DB_PATH.exists()
    existing_tables = get_existing_tables()
    missing_tables = [t for t in REQUIRED_TABLES if t not in existing_tables]
    return {
        "db_path": str(DB_PATH),
        "db_exists": db_exists,
        "required_tables": REQUIRED_TABLES,
        "existing_tables": sorted(existing_tables),
        "missing_tables": missing_tables,
        "tables_ok": len(missing_tables) == 0,
    }
