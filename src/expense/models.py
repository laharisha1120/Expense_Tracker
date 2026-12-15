"""Transaction record and the allowed categories."""
from dataclasses import dataclass, asdict

INCOME = "income"
EXPENSE = "expense"

CATEGORIES = {
    INCOME: ["Salary", "Freelance", "Other Income"],
    EXPENSE: ["Food", "Rent", "Transport", "Utilities", "Entertainment",
              "Shopping", "Health", "Education", "Other"],
}


@dataclass
class Transaction:
    date: str            # YYYY-MM-DD
    type: str            # "income" or "expense"
    category: str
    amount: float        # always positive; the type says which direction
    description: str = ""
    id: int | None = None

    def to_dict(self) -> dict:
        return asdict(self)
