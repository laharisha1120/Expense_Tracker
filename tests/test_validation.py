import sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from expense import validation as v


class ValidationTests(unittest.TestCase):
    def test_valid_transaction_normalised(self):
        t = v.validate_transaction("2025-03-05", "EXPENSE", "food", "1,250.50", " lunch ")
        self.assertEqual((t.type, t.category, t.amount, t.description), ("expense", "Food", 1250.5, "lunch"))

    def test_zero_and_negative_amount(self):
        for bad in (0, "0", -10, "-0.5"):
            with self.assertRaisesRegex(v.ValidationError, "greater than zero", msg=str(bad)):
                v.parse_amount(bad)

    def test_non_numeric_and_blank_amount(self):
        for bad in ("abc", "", None, "nan", "inf"):
            with self.assertRaises(v.ValidationError, msg=str(bad)):
                v.parse_amount(bad)

    def test_invalid_dates(self):
        for bad in ("2025-13-01", "2025-02-30", "05/03/2025", "", None):
            with self.assertRaises(v.ValidationError, msg=str(bad)):
                v.parse_date(bad)

    def test_unknown_category(self):
        with self.assertRaisesRegex(v.ValidationError, "unknown expense category"):
            v.parse_category("Crypto", "expense")

    def test_category_must_match_type(self):
        with self.assertRaises(v.ValidationError):
            v.parse_category("Salary", "expense")
        self.assertEqual(v.parse_category("salary", "income"), "Salary")

    def test_invalid_type(self):
        with self.assertRaises(v.ValidationError):
            v.parse_type("gift")

    def test_month(self):
        self.assertEqual(v.parse_month("2025-03"), "2025-03")
        for bad in ("2025-13", "25-03", "2025/03", ""):
            with self.assertRaises(v.ValidationError, msg=bad):
                v.parse_month(bad)


if __name__ == "__main__":
    unittest.main()
