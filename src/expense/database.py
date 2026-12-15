"""SQLite persistence for transactions and the monthly budget."""
import sqlite3
from pathlib import Path

import pandas as pd

from .logger import get_logger
from .models import Transaction
from .validation import ValidationError, parse_amount, parse_category, parse_date, parse_type, validate_transaction

log = get_logger()

SCHEMA = """
CREATE TABLE IF NOT EXISTS transactions (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    date        TEXT NOT NULL,
    type        TEXT NOT NULL CHECK (type IN ('income','expense')),
    category    TEXT NOT NULL,
    amount      REAL NOT NULL CHECK (amount > 0),
    description TEXT NOT NULL DEFAULT ''
);
CREATE TABLE IF NOT EXISTS settings (key TEXT PRIMARY KEY, value TEXT NOT NULL);
"""
COLUMNS = ["id", "date", "type", "category", "amount", "description"]


class NotFoundError(LookupError):
    """No transaction with the requested id."""


class TrackerDB:
    def __init__(self, path="expenses.db"):
        self.path = str(path)
        if self.path != ":memory:":
            Path(self.path).parent.mkdir(parents=True, exist_ok=True)
        self.conn = sqlite3.connect(self.path)
        self.conn.executescript(SCHEMA)

    def close(self):
        self.conn.close()

    # ---- create / read ------------------------------------------------
    def add(self, tx: Transaction) -> int:
        with self.conn:
            cur = self.conn.execute(
                "INSERT INTO transactions (date, type, category, amount, description) VALUES (?,?,?,?,?)",
                (tx.date, tx.type, tx.category, tx.amount, tx.description))
        return cur.lastrowid

    def exists(self, tx: Transaction) -> bool:
        row = self.conn.execute(
            "SELECT 1 FROM transactions WHERE date=? AND type=? AND category=? AND amount=? AND description=?",
            (tx.date, tx.type, tx.category, tx.amount, tx.description)).fetchone()
        return row is not None

    def get(self, tx_id: int) -> Transaction:
        row = self.conn.execute(f"SELECT {', '.join(COLUMNS)} FROM transactions WHERE id = ?", (tx_id,)).fetchone()
        if row is None:
            raise NotFoundError(f"no transaction with id {tx_id}")
        return Transaction(date=row[1], type=row[2], category=row[3], amount=row[4], description=row[5], id=row[0])

    def list_transactions(self, month: str | None = None) -> pd.DataFrame:
        sql = f"SELECT {', '.join(COLUMNS)} FROM transactions"
        params = ()
        if month:
            sql += " WHERE substr(date, 1, 7) = ?"
            params = (month,)
        return pd.read_sql_query(sql + " ORDER BY date, id", self.conn, params=params)

    # ---- update / delete ---------------------------------------------
    def update(self, tx_id: int, **changes) -> Transaction:
        """Edit fields of an existing transaction (date, type, category, amount, description)."""
        current = self.get(tx_id)               # raises NotFoundError
        new = validate_transaction(
            changes.get("date", current.date), changes.get("type", current.type),
            changes.get("category", current.category), changes.get("amount", current.amount),
            changes.get("description", current.description))
        with self.conn:
            self.conn.execute(
                "UPDATE transactions SET date=?, type=?, category=?, amount=?, description=? WHERE id=?",
                (new.date, new.type, new.category, new.amount, new.description, tx_id))
        new.id = tx_id
        log.info("transaction %d updated", tx_id)
        return new

    def delete(self, tx_id: int) -> None:
        self.get(tx_id)                          # raises NotFoundError
        with self.conn:
            self.conn.execute("DELETE FROM transactions WHERE id = ?", (tx_id,))
        log.info("transaction %d deleted", tx_id)

    # ---- budget -------------------------------------------------------
    def set_budget(self, amount) -> float:
        value = parse_amount(amount)
        with self.conn:
            self.conn.execute("INSERT INTO settings (key, value) VALUES ('monthly_budget', ?) "
                              "ON CONFLICT(key) DO UPDATE SET value = excluded.value", (str(value),))
        return value

    def get_budget(self):
        row = self.conn.execute("SELECT value FROM settings WHERE key = 'monthly_budget'").fetchone()
        return float(row[0]) if row else None

    def clear_budget(self) -> None:
        with self.conn:
            self.conn.execute("DELETE FROM settings WHERE key = 'monthly_budget'")
