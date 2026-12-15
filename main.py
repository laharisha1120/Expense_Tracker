"""Smart Expense Tracker and Monthly Report - entry point.

Usage:
    python main.py                               interactive menu (demo database in output/expenses.db)
    python main.py --report --month 2025-03      print + save the monthly report and charts, no menu
    python main.py --db my_expenses.db           use your own, initially empty, database
    python main.py --report --budget 30000       set the monthly budget, then report
"""
import argparse
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))

from expense import analysis, charts, csv_io, report                      # noqa: E402
from expense.database import NotFoundError, TrackerDB                     # noqa: E402
from expense.logger import LOG_FILE, get_logger                           # noqa: E402
from expense.models import CATEGORIES                                     # noqa: E402
from expense.validation import ValidationError, parse_month, validate_transaction  # noqa: E402

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "output"
DEMO_DB = OUT / "expenses.db"
SAMPLE_CSV = ROOT / "data" / "sample_transactions.csv"
DEMO_BUDGET = 30000
log = get_logger()


def latest_month(db) -> str:
    df = db.list_transactions()
    return df["date"].max()[:7] if not df.empty else date.today().strftime("%Y-%m")


def ask(prompt, default=None):
    text = input(f"{prompt}{f' [{default}]' if default else ''}: ").strip()
    return text or default or ""


def import_with_feedback(db, path):
    try:
        added, dups, rejected = csv_io.import_csv(db, path)
    except (FileNotFoundError, ValidationError) as exc:
        log.error("import failed: %s", exc)
        print(f"Import failed: {exc}")
        return
    print(f"Imported {added} transactions ({dups} duplicates skipped, {len(rejected)} invalid rows rejected).")
    for line, reason, _ in rejected:
        print(f"  line {line}: {reason}")
    if rejected:
        print(f"(details logged to {LOG_FILE.relative_to(ROOT)})")


def budget_warning(db, month):
    s = analysis.monthly_summary(db.list_transactions(month), month)
    info = analysis.budget_status(s["expenses"], db.get_budget())
    if info and info["status"] != "ok":
        print(">>", analysis.budget_message(info))


def show(df):
    print(df.to_string(index=False) if not df.empty else "No transactions found.")


def write_outputs(db, month):
    charts.use_headless_backend()
    OUT.mkdir(exist_ok=True)
    df, budget = db.list_transactions(), db.get_budget()
    text = report.build_report(df[df["date"].str.slice(0, 7) == month], month, budget)
    (OUT / f"report_{month}.txt").write_text(text, encoding="utf-8")
    charts.category_chart(analysis.category_spending(df, month), month, OUT / f"category_{month}.png")
    charts.trend_chart(analysis.monthly_trend(df), budget, OUT / "monthly_trend.png")
    return text


MENU = """
===== Smart Expense Tracker =====
 1. Add transaction          6. Set / clear monthly budget
 2. View transactions        7. Import from CSV
 3. Edit transaction         8. Export to CSV
 4. Delete transaction       9. Show charts
 5. Monthly summary          0. Exit
"""


def menu(db):
    while True:
        print(MENU)
        choice = input("Choose an option: ").strip()
        try:
            if choice == "1":
                print("Categories - income:", ", ".join(CATEGORIES["income"]), "| expense:", ", ".join(CATEGORIES["expense"]))
                tx = validate_transaction(ask("Date YYYY-MM-DD", date.today().isoformat()), ask("Type (income/expense)"),
                                          ask("Category"), ask("Amount"), ask("Description"))
                print(f"Saved with id {db.add(tx)}.")
                if tx.type == "expense":
                    budget_warning(db, tx.date[:7])
            elif choice == "2":
                month = ask("Month YYYY-MM (blank = all)")
                show(db.list_transactions(parse_month(month) if month else None))
            elif choice == "3":
                tx_id = int(ask("Transaction id"))
                current = db.get(tx_id)
                print("Current:", current)
                print("Press Enter to keep a value.")
                new = db.update(tx_id, date=ask("Date", current.date), type=ask("Type", current.type),
                                category=ask("Category", current.category), amount=ask("Amount", f"{current.amount:g}"),
                                description=ask("Description", current.description))
                print("Updated:", new)
            elif choice == "4":
                tx_id = int(ask("Transaction id"))
                print("Deleting:", db.get(tx_id))
                if ask("Confirm (y/n)", "n").lower() == "y":
                    db.delete(tx_id)
                    print("Deleted.")
            elif choice == "5":
                month = parse_month(ask("Month YYYY-MM", latest_month(db)))
                df = db.list_transactions()
                print(report.build_report(df[df["date"].str.slice(0, 7) == month], month, db.get_budget()))
            elif choice == "6":
                value = ask("Monthly budget amount (blank = clear)")
                if value:
                    print(f"Budget set to {db.set_budget(value):,.2f}")
                else:
                    db.clear_budget()
                    print("Budget cleared.")
            elif choice == "7":
                import_with_feedback(db, ask("CSV file", str(SAMPLE_CSV.relative_to(ROOT))))
            elif choice == "8":
                month = ask("Month YYYY-MM (blank = all)")
                path = ask("Output file", "output/export.csv")
                n = csv_io.export_csv(db, path, parse_month(month) if month else None)
                print(f"Exported {n} transactions to {path}")
            elif choice == "9":
                month = parse_month(ask("Month YYYY-MM", latest_month(db)))
                df = db.list_transactions()
                OUT.mkdir(exist_ok=True)
                charts.category_chart(analysis.category_spending(df, month), month, OUT / f"category_{month}.png", show=True)
                charts.trend_chart(analysis.monthly_trend(df), db.get_budget(), OUT / "monthly_trend.png", show=True)
            elif choice == "0":
                print("Goodbye!")
                return
            else:
                print("Invalid option, try again.")
        except ValidationError as exc:
            log.error("menu %s: %s", choice, exc)
            print(f"Invalid input: {exc}")
        except NotFoundError as exc:
            log.error("menu %s: %s", choice, exc)
            print(f"Error: {exc}")
        except ValueError:
            print("Please enter a whole number for the id.")


def main(argv=None):
    p = argparse.ArgumentParser(description="Smart Expense Tracker")
    p.add_argument("--db", help="SQLite file to use (default: demo database in output/, pre-loaded with sample data)")
    p.add_argument("--report", action="store_true", help="non-interactive: print and save the monthly report")
    p.add_argument("--month", help="month for the report, YYYY-MM (default: latest month with data)")
    p.add_argument("--budget", type=float, help="set the monthly budget before running")
    args = p.parse_args(argv)

    OUT.mkdir(exist_ok=True)
    db = TrackerDB(args.db or DEMO_DB)
    try:
        if not args.db and db.list_transactions().empty and SAMPLE_CSV.exists():
            print("Demo database is empty - importing sample data.")
            import_with_feedback(db, SAMPLE_CSV)
            if db.get_budget() is None:
                db.set_budget(DEMO_BUDGET)
        if args.budget is not None:
            try:
                db.set_budget(args.budget)
            except ValidationError as exc:
                sys.exit(f"Invalid budget: {exc}")
        if args.report:
            try:
                month = parse_month(args.month) if args.month else latest_month(db)
            except ValidationError as exc:
                sys.exit(f"Invalid month: {exc}")
            print(write_outputs(db, month))
            print(f"Saved report_{month}.txt, category_{month}.png and monthly_trend.png in output/")
        else:
            menu(db)
    finally:
        db.close()


if __name__ == "__main__":
    main()
