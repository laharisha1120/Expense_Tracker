"""Monthly summaries with Pandas."""
import pandas as pd

WARN_AT = 80.0   # percent of budget at which a warning is shown


def _month_df(df: pd.DataFrame, month: str) -> pd.DataFrame:
    return df[df["date"].str.slice(0, 7) == month]


def monthly_summary(df: pd.DataFrame, month: str) -> dict:
    """Income, expenses and balance for one month. An empty month gives zeros."""
    m = _month_df(df, month)
    income = round(float(m.loc[m["type"] == "income", "amount"].sum()), 2)
    expenses = round(float(m.loc[m["type"] == "expense", "amount"].sum()), 2)
    return {"month": month, "transactions": int(len(m)), "income": income, "expenses": expenses,
            "balance": round(income - expenses, 2),
            "savings_rate": round(100 * (income - expenses) / income, 1) if income else None}


def category_spending(df: pd.DataFrame, month: str) -> pd.DataFrame:
    """Expense total per category for the month, with each category's share of spending."""
    m = _month_df(df, month)
    m = m[m["type"] == "expense"]
    out = m.groupby("category", as_index=False)["amount"].sum().sort_values("amount", ascending=False)
    total = out["amount"].sum()
    out["share_pct"] = (100 * out["amount"] / total).round(1) if total else 0.0
    out["amount"] = out["amount"].round(2)
    return out.reset_index(drop=True)


def monthly_trend(df: pd.DataFrame) -> pd.DataFrame:
    """Income / expenses / balance for every month between the first and last transaction (gaps = 0)."""
    if df.empty:
        return pd.DataFrame(columns=["month", "income", "expenses", "balance"])
    d = df.assign(month=df["date"].str.slice(0, 7))
    pivot = d.pivot_table(index="month", columns="type", values="amount", aggfunc="sum", fill_value=0)
    for col in ("income", "expense"):
        if col not in pivot:
            pivot[col] = 0.0
    full = pd.period_range(pivot.index.min(), pivot.index.max(), freq="M").astype(str)
    pivot = pivot.reindex(full, fill_value=0)
    out = pd.DataFrame({"month": full, "income": pivot["income"].round(2).values,
                        "expenses": pivot["expense"].round(2).values})
    out["balance"] = (out["income"] - out["expenses"]).round(2)
    return out


def budget_status(spent: float, budget):
    """Compare spending with the monthly budget. None if no budget set."""
    if budget is None:
        return None
    pct = round(100 * spent / budget, 1)
    if spent > budget:
        status = "exceeded"
    elif pct >= WARN_AT:
        status = "warning"
    else:
        status = "ok"
    return {"budget": budget, "spent": spent, "remaining": round(budget - spent, 2),
            "used_pct": pct, "status": status}


def budget_message(info) -> str:
    if info is None:
        return "No monthly budget set."
    if info["status"] == "exceeded":
        return f"WARNING: budget exceeded by {abs(info['remaining']):,.2f} ({info['used_pct']}% of {info['budget']:,.2f} used)."
    if info["status"] == "warning":
        return f"Careful: {info['used_pct']}% of the {info['budget']:,.2f} budget used, {info['remaining']:,.2f} left."
    return f"Within budget: {info['used_pct']}% used, {info['remaining']:,.2f} left."
