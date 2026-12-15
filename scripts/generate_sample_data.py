"""Generate data/sample_transactions.csv (deterministic), with deliberate bad rows. April 2025 is left empty."""
import csv
import random
from datetime import date
from pathlib import Path

random.seed(11)
OUT = Path(__file__).resolve().parents[1] / "data" / "sample_transactions.csv"
rows = []
for month in (1, 2, 3, 5, 6):
    d = lambda day: date(2025, month, day).isoformat()
    rows.append((d(1), "income", "Salary", 60000, "Monthly salary"))
    if month in (2, 5, 6):
        rows.append((d(18), "income", "Freelance", random.choice([6000, 8500, 12000]), "Website project"))
    rows.append((d(2), "expense", "Rent", 15000, "House rent"))
    rows.append((d(5), "expense", "Utilities", random.randint(1800, 2600), "Electricity and internet"))
    rows.append((d(7), "expense", "Education", 2500, "Online course subscription"))
    for _ in range(random.randint(9, 13)):
        cat, lo, hi, desc = random.choice([
            ("Food", 150, 900, "Groceries / eating out"), ("Food", 200, 1400, "Restaurant"),
            ("Transport", 60, 700, "Metro / cab"), ("Entertainment", 250, 1800, "Movies / games"),
            ("Shopping", 500, 4500, "Clothes / accessories"), ("Health", 200, 1500, "Pharmacy / clinic"),
            ("Other", 100, 900, "Miscellaneous")])
        rows.append((d(random.randint(3, 28)), "expense", cat, random.randint(lo, hi), desc))
rows.sort()
rows += [  # deliberately invalid rows: each should be rejected and logged
    ("2025-03-10", "expense", "Food", 0, "Zero amount"),
    ("2025-03-11", "expense", "Transport", -250, "Negative amount"),
    ("2025-13-40", "expense", "Food", 300, "Invalid date"),
    ("2025-03-12", "expense", "Crypto", 500, "Unknown category"),
    ("2025-03-13", "gift", "Food", 500, "Unknown type"),
]
with OUT.open("w", newline="", encoding="utf-8") as fh:
    w = csv.writer(fh)
    w.writerow(["date", "type", "category", "amount", "description"])
    w.writerows(rows)
print(f"Wrote {len(rows)} rows to {OUT}")
