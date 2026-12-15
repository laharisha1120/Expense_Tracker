# Smart Expense Tracker and Monthly Report

HCL Placement Training – Capstone Project 4 (Python, OOP, SQLite, CSV, datetime, Pandas, Matplotlib).

A menu-driven personal finance tracker: record income and expenses, store them in SQLite,
import/export CSV, and get a monthly summary with category-wise spending, charts and budget warnings.

## Features
- `Transaction` dataclass: date, type, category, amount, description
- **Add / view / edit / delete** transactions from a menu
- Validation: real calendar date (`YYYY-MM-DD`), type (`income`/`expense`), amount **> 0**,
  category must exist **and** match the type (e.g. `Salary` is not an expense category)
- **SQLite** persistence (`transactions` and `settings` tables, with CHECK constraints as a second safety net)
- **CSV import** (invalid rows rejected and logged, valid ones kept, exact duplicates skipped) and **CSV export** (all or one month)
- Pandas monthly **income, expenses, balance, savings rate** and **category-wise spending** with % share
- Matplotlib **category pie chart** and **monthly income-vs-spending chart** (with the budget line)
- Optional enhancement done: **monthly budget limit** – a warning appears when an expense takes the month to 80%+ of the budget,
  and in every report (`ok` / `warning` / `exceeded`)
- Error handling: bad input never crashes the menu; problems are logged to `output/tracker.log`

Categories – income: Salary, Freelance, Other Income · expense: Food, Rent, Transport, Utilities, Entertainment, Shopping, Health, Education, Other.

## Setup (VS Code)
1. Open this folder in VS Code (`File > Open Folder`) and install the Python extension if prompted.
2. In a terminal:
   ```
   python -m venv .venv
   .venv\Scripts\activate        (Windows)      source .venv/bin/activate   (macOS/Linux)
   pip install -r requirements.txt
   ```
3. `Ctrl+Shift+P` > *Python: Select Interpreter* > `.venv`.

## Run
| Task | Command |
|---|---|
| Interactive menu (demo data) | `python main.py` (or F5 > *Expense Tracker: interactive menu*) |
| Monthly report + charts, no menu | `python main.py --report --month 2025-03` |
| Set a budget, then report | `python main.py --report --budget 30000` |
| Use your own empty database | `python main.py --db my_expenses.db` |
| Unit tests | `python -m unittest discover -s tests -v` (or the VS Code Testing panel) |
| Regenerate sample CSV | `python scripts/generate_sample_data.py` |

The first run with the default database imports `data/sample_transactions.csv` and sets a demo budget of 30,000.
Use `--db your_file.db` for real data so demo records don't mix with yours.

Menu: 1 add · 2 view · 3 edit · 4 delete · 5 monthly summary · 6 budget · 7 import CSV · 8 export CSV · 9 charts · 0 exit.

## Layout
```
main.py                 entry point (menu + --report)
src/expense/            models, validation, database, csv_io, analysis, report, charts, logger
data/                   sample_transactions.csv (87 rows incl. 5 deliberately invalid)
tests/                  32 unittest cases
scripts/generate_sample_data.py
output/                 expenses.db, report_*.txt, category_*.png, monthly_trend.png, tracker.log
```

## Assignment test cases covered
| Case | Handled in | Result |
|---|---|---|
| Zero or negative amount | `validation.parse_amount` | "amount must be greater than zero" (sample CSV lines 84–85) |
| Invalid date | `validation.parse_date` | rejected, e.g. `2025-13-40`, `2025-02-30` |
| Unknown category | `validation.parse_category` | lists the allowed categories |
| Empty month | `analysis.monthly_summary` / `report` | April 2025: "No transactions recorded", zeros in the trend chart |
| Editing a non-existent transaction | `TrackerDB.update` | `NotFoundError` → "no transaction with id 999" |
| Extra | unknown type, category/type mismatch, bad CSV columns, missing file, failed edit leaves row unchanged, deleting a missing id | tested in `tests/` |

## Sample results (demo data)
- March 2025: income 60,000 · expenses 25,597 · balance 34,403 · savings rate 57.3%; Rent is 58.6% of spending; 85.3% of budget used (warning)
- January 2025: expenses 34,718 – **budget exceeded** by 4,718
- 82 valid transactions imported, 5 invalid rows rejected

## Submission checklist
- [x] Python code and database – `src/expense/`, `main.py`, `output/expenses.db`
- [x] Sample transaction CSV – `data/sample_transactions.csv`
- [x] Monthly report and charts – `output/report_*.txt`, `output/*.png`
- [x] Test cases and user instructions – `tests/`, this README
- [ ] Screenshots – capture the menu, add-transaction and report screens when you run it in VS Code

## Viva notes
- Amount is always stored as a positive number; the `type` field decides whether it adds to income or expenses.
- `update()` validates the *merged* record before writing, so a bad edit leaves the original untouched.
- CSV import re-validates every row with the same function as the menu, so both paths share one set of rules.
- Re-importing a file skips exact duplicates (same date, type, category, amount, description). Two genuinely identical
  purchases in the same CSV would therefore count once on import – add the second one through the menu.
- Monthly trend re-indexes to every month in range so gaps show as 0 instead of disappearing.
