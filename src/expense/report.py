"""Text report for one month."""
from datetime import date

from . import analysis


def build_report(df, month: str, budget=None) -> str:
    s = analysis.monthly_summary(df, month)
    L = ["=" * 60, f"  MONTHLY FINANCIAL REPORT - {month}", f"  Generated: {date.today()}", "=" * 60, ""]
    if s["transactions"] == 0:
        return "\n".join(L + [f"No transactions recorded for {month}.", ""])
    L += [f"  Transactions : {s['transactions']}", f"  Income       : {s['income']:>12,.2f}",
          f"  Expenses     : {s['expenses']:>12,.2f}", f"  Balance      : {s['balance']:>12,.2f}",
          f"  Savings rate : {s['savings_rate']}%" if s["savings_rate"] is not None else "  Savings rate : n/a (no income)", ""]
    cats = analysis.category_spending(df, month)
    L.append("SPENDING BY CATEGORY")
    L.append(cats.to_string(index=False) if not cats.empty else "  No expenses this month.")
    L += ["", "BUDGET", "  " + analysis.budget_message(analysis.budget_status(s["expenses"], budget)), ""]
    return "\n".join(L)
