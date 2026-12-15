import csv, sys, tempfile, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from expense import csv_io
from expense.database import NotFoundError, TrackerDB
from expense.models import Transaction
from expense.validation import ValidationError


def tx(date="2025-01-10", t="expense", cat="Food", amt=100.0, desc=""):
    return Transaction(date, t, cat, amt, desc)


class DatabaseTests(unittest.TestCase):
    def setUp(self):
        self.db = TrackerDB(":memory:")

    def test_add_and_get(self):
        i = self.db.add(tx(desc="lunch"))
        self.assertEqual(self.db.get(i).description, "lunch")

    def test_list_by_month(self):
        self.db.add(tx("2025-01-10"))
        self.db.add(tx("2025-02-10"))
        self.assertEqual(len(self.db.list_transactions("2025-02")), 1)
        self.assertEqual(len(self.db.list_transactions()), 2)

    def test_edit_existing(self):
        i = self.db.add(tx())
        new = self.db.update(i, amount="250", category="rent")
        self.assertEqual((new.amount, new.category), (250.0, "Rent"))
        self.assertEqual(self.db.get(i).amount, 250.0)

    def test_edit_non_existent(self):
        with self.assertRaises(NotFoundError):
            self.db.update(999, amount=5)

    def test_edit_with_invalid_value_leaves_row_unchanged(self):
        i = self.db.add(tx(amt=100))
        with self.assertRaises(ValidationError):
            self.db.update(i, amount=-5)
        self.assertEqual(self.db.get(i).amount, 100.0)

    def test_delete(self):
        i = self.db.add(tx())
        self.db.delete(i)
        with self.assertRaises(NotFoundError):
            self.db.get(i)

    def test_delete_non_existent(self):
        with self.assertRaises(NotFoundError):
            self.db.delete(42)

    def test_budget_roundtrip(self):
        self.assertIsNone(self.db.get_budget())
        self.db.set_budget("5000")
        self.db.set_budget(7000)                 # overwrite
        self.assertEqual(self.db.get_budget(), 7000.0)
        self.db.clear_budget()
        self.assertIsNone(self.db.get_budget())

    def test_invalid_budget(self):
        with self.assertRaises(ValidationError):
            self.db.set_budget(0)


class CsvTests(unittest.TestCase):
    def setUp(self):
        self.db = TrackerDB(":memory:")
        self.tmp = Path(tempfile.mkdtemp())

    def write(self, text, name="in.csv"):
        p = self.tmp / name
        p.write_text(text, encoding="utf-8")
        return p

    def test_import_valid_and_invalid_rows(self):
        p = self.write("date,type,category,amount,description\n"
                       "2025-01-01,income,Salary,50000,pay\n"
                       "2025-01-02,expense,Food,0,zero\n"
                       "2025-99-02,expense,Food,10,baddate\n"
                       "2025-01-03,expense,Crypto,10,badcat\n"
                       "2025-01-04,expense,Food,120,ok\n")
        added, dups, rejected = csv_io.import_csv(self.db, p)
        self.assertEqual((added, dups, len(rejected)), (2, 0, 3))

    def test_reimport_skips_duplicates(self):
        p = self.write("date,type,category,amount,description\n2025-01-01,income,Salary,50000,pay\n")
        csv_io.import_csv(self.db, p)
        added, dups, _ = csv_io.import_csv(self.db, p)
        self.assertEqual((added, dups), (0, 1))

    def test_missing_columns(self):
        with self.assertRaisesRegex(ValidationError, "missing column"):
            csv_io.import_csv(self.db, self.write("date,amount\n2025-01-01,5\n"))

    def test_missing_file(self):
        with self.assertRaises(FileNotFoundError):
            csv_io.import_csv(self.db, self.tmp / "nope.csv")

    def test_empty_file_body(self):
        self.assertEqual(csv_io.import_csv(self.db, self.write("date,type,category,amount,description\n")), (0, 0, []))

    def test_export_roundtrip(self):
        self.db.add(tx("2025-01-10", amt=100, desc="a"))
        self.db.add(tx("2025-02-10", amt=200, desc="b"))
        out = self.tmp / "out.csv"
        self.assertEqual(csv_io.export_csv(self.db, out, "2025-02"), 1)
        with out.open(newline="") as fh:
            rows = list(csv.DictReader(fh))
        self.assertEqual(rows[0]["description"], "b")
        fresh = TrackerDB(":memory:")
        self.assertEqual(csv_io.import_csv(fresh, out)[0], 1)


if __name__ == "__main__":
    unittest.main()
