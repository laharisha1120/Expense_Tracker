"""Validation of user / file input. Raises ValidationError with a readable message."""
import re
from datetime import datetime

from .models import CATEGORIES, EXPENSE, INCOME, Transaction

MONTH_RE = re.compile(r"^\d{4}-(0[1-9]|1[0-2])$")


class ValidationError(ValueError):
    """Bad user input."""


def parse_date(value) -> str:
    text = str(value or "").strip()
    if not text:
        raise ValidationError("date is required")
    try:
        return datetime.strptime(text, "%Y-%m-%d").date().isoformat()
    except ValueError:
        raise ValidationError(f"invalid date '{text}' (use YYYY-MM-DD)")


def parse_type(value) -> str:
    text = str(value or "").strip().lower()
    if text not in (INCOME, EXPENSE):
        raise ValidationError(f"type must be 'income' or 'expense', got '{text}'")
    return text


def parse_amount(value) -> float:
    text = str(value if value is not None else "").strip().replace(",", "")
    if not text:
        raise ValidationError("amount is required")
    try:
        amount = float(text)
    except ValueError:
        raise ValidationError(f"amount '{text}' is not a number")
    if amount != amount or amount in (float("inf"), float("-inf")):
        raise ValidationError("amount must be a finite number")
    if amount <= 0:
        raise ValidationError(f"amount must be greater than zero, got {amount:g}")
    return round(amount, 2)


def parse_category(value, tx_type: str) -> str:
    text = str(value or "").strip()
    for allowed in CATEGORIES[tx_type]:
        if allowed.lower() == text.lower():
            return allowed
    raise ValidationError(f"unknown {tx_type} category '{text}'. Allowed: {', '.join(CATEGORIES[tx_type])}")


def parse_month(value) -> str:
    text = str(value or "").strip()
    if not MONTH_RE.match(text):
        raise ValidationError(f"invalid month '{text}' (use YYYY-MM)")
    return text


def validate_transaction(date, tx_type, category, amount, description="") -> Transaction:
    t = parse_type(tx_type)
    return Transaction(parse_date(date), t, parse_category(category, t), parse_amount(amount),
                       str(description or "").strip())
