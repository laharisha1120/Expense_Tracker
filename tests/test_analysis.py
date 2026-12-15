import sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import pandas as pd
from expense import analysis, report
from expense.database import TrackerDB
from expense.models import Transaction


def build_db():
    db = TrackerDB(":memory:")
    for d, t, c, a in [
        ("2025-01-01", "income", "Salary", 50000), ("2025-01-02", "expense", "Rent", 15000),
        ("2025-01-10", "expense", "Food", 3000), ("2025-01-20", "expense", "Food", 1000),
        ("2025-01-21", "expense", "Transport", 1000),
        ("2025-03-01", "income", "Salary", 50000), ("2025-03-05", "expense", "Shopping", 4000),
    ]:
        db.add(Transaction(d, t, c, a))
    return db


class AnalysisTests(unittest.TestCase):
    def setUp(self):
        self.df = build_db().list_transactions()

    def test_monthly_summary(self):
        s = analysis.monthly_summary(self.df, "2025-01")
        self.assertEqual((s["income"], s["expenses"], s["balance"]), (50000, 20000, 30000))
        self.assertEqual(s["savings_rate"], 60.0)

    def test_empty_month_is_zero(self):
        s = analysis.monthly_summary(self.df, "2025-02")
        self.assertEqual((s["transactions"], s["income"], s["expenses"], s["balance"], s["savings_rate"]),
                         (0, 0, 0, 0, None))

    def test_category_spending_sorted_with_share(self):
        c = analysis.category_spending(self.df, "2025-01")
        self.assertEqual(list(c["category"]), ["Rent", "Food", "Transport"])
        self.assertEqual(c.iloc[0]["share_pct"], 75.0)
        self.assertEqual(c.set_index("category").loc["Food", "amount"], 4000)

    def test_category_spending_empty_month(self):
        self.assertTrue(analysis.category_spending(self.df, "2025-02").empty)

    def test_trend_fills_missing_month(self):
        t = analysis.monthly_trend(self.df)
        self.assertEqual(list(t["month"]), ["2025-01", "2025-02", "2025-03"])
        self.assertEqual(list(t["expenses"]), [20000, 0, 4000])
        self.assertEqual(list(t["balance"]), [30000, 0, 46000])

    def test_trend_with_only_income(self):
        df = pd.DataFrame([{"id": 1, "date": "2025-01-01", "type": "income", "category": "Salary",
                            "amount": 10.0, "description": ""}])
        self.assertEqual(list(analysis.monthly_trend(df)["expenses"]), [0])

    def test_trend_empty(self):
        self.assertTrue(analysis.monthly_trend(self.df.iloc[0:0]).empty)

    def test_budget_status_levels(self):
        self.assertIsNone(analysis.budget_status(100, None))
        self.assertEqual(analysis.budget_status(50, 100)["status"], "ok")
        self.assertEqual(analysis.budget_status(80, 100)["status"], "warning")
        self.assertEqual(analysis.budget_status(100, 100)["status"], "warning")   # exactly at the limit is not over it
        info = analysis.budget_status(120, 100)
        self.assertEqual((info["status"], info["remaining"]), ("exceeded", -20))
        self.assertIn("exceeded", analysis.budget_message(info))

    def test_report_text(self):
        jan = self.df[self.df["date"].str.startswith("2025-01")]
        text = report.build_report(jan, "2025-01", budget=15000)
        self.assertIn("Rent", text)
        self.assertIn("exceeded", text)
        self.assertIn("No transactions recorded", report.build_report(self.df.iloc[0:0], "2025-02"))


if __name__ == "__main__":
    unittest.main()
