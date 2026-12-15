"""Matplotlib charts."""
from pathlib import Path

import matplotlib
import matplotlib.pyplot as plt


def use_headless_backend():
    matplotlib.use("Agg")


def _finish(fig, path, show):
    fig.tight_layout()
    if path:
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        fig.savefig(path, dpi=130)
    if show:
        plt.show()
    plt.close(fig)


def category_chart(cat_df, month, path=None, show=False):
    fig, ax = plt.subplots(figsize=(7, 5))
    if cat_df.empty:
        ax.text(0.5, 0.5, "No expenses this month", ha="center", va="center")
        ax.axis("off")
    else:
        ax.pie(cat_df["amount"], labels=cat_df["category"], autopct="%1.0f%%", startangle=90, counterclock=False)
    ax.set_title(f"Spending by Category - {month}")
    _finish(fig, path, show)


def trend_chart(trend_df, budget=None, path=None, show=False):
    fig, ax = plt.subplots(figsize=(9, 4.8))
    x = range(len(trend_df))
    w = 0.38
    ax.bar([i - w / 2 for i in x], trend_df["income"], w, label="Income", color="#2a9d8f")
    ax.bar([i + w / 2 for i in x], trend_df["expenses"], w, label="Expenses", color="#e76f51")
    if budget:
        ax.axhline(budget, color="#264653", linestyle="--", linewidth=1, label=f"Budget ({budget:,.0f})")
    ax.set_xticks(list(x))
    ax.set_xticklabels(trend_df["month"])
    ax.set_title("Monthly Income vs Spending")
    ax.set_ylabel("Amount")
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.1), ncol=3, frameon=False)
    _finish(fig, path, show)
