"""CSV import / export of transactions."""
import csv
from pathlib import Path

from .database import COLUMNS, TrackerDB
from .logger import get_logger
from .validation import ValidationError, validate_transaction

log = get_logger()


def import_csv(db: TrackerDB, path):
    """Import rows (date,type,category,amount,description). Returns (added, skipped_duplicates, rejected).

    Invalid rows are logged and listed in `rejected` as (line_number, reason, row); valid rows are kept.
    """
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(f"file not found: {path}")
    added = duplicates = 0
    rejected = []
    with path.open(newline="", encoding="utf-8") as fh:
        reader = csv.DictReader(fh)
        missing = {"date", "type", "category", "amount"} - set(reader.fieldnames or [])
        if missing:
            raise ValidationError(f"CSV is missing column(s): {', '.join(sorted(missing))}")
        for line_no, row in enumerate(reader, start=2):       # line 1 is the header
            try:
                tx = validate_transaction(row.get("date"), row.get("type"), row.get("category"),
                                          row.get("amount"), row.get("description"))
            except ValidationError as exc:
                log.error("%s line %d rejected: %s | %s", path.name, line_no, exc, row)
                rejected.append((line_no, str(exc), row))
                continue
            if db.exists(tx):
                duplicates += 1
                continue
            db.add(tx)
            added += 1
    log.info("import %s: %d added, %d duplicates, %d rejected", path.name, added, duplicates, len(rejected))
    return added, duplicates, rejected


def export_csv(db: TrackerDB, path, month=None) -> int:
    """Write transactions to CSV (optionally one month). Returns the number of rows written."""
    df = db.list_transactions(month)
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    df[COLUMNS[1:]].to_csv(path, index=False)          # id is database-internal, so omit it
    return len(df)
