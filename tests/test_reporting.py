import csv
import unittest
from datetime import date

from evidence import DATA, SELECTION
from reporting import classify, metrics

CUTOFF = date(2025, 4, 12)


def row(receipt="", due="2025-04-05", unit="Demo 01"):
    return dict(unit=unit, period="2025-03", due=due, received=receipt)


class ReportingTests(unittest.TestCase):
    def test_deadline_inclusive(self):
        report, = classify([row("2025-04-05")], CUTOFF)
        self.assertEqual((report["status"], report["days"]), ("On time", 0))

    def test_late_days_stop_at_receipt(self):
        report, = classify([row("2025-04-07")], CUTOFF)
        self.assertEqual((report["status"], report["days"]), ("Late", 2))

    def test_unreceived_and_future_receipt(self):
        for value in ["", "2025-04-13"]:
            report, = classify([row(value)], CUTOFF)
            self.assertEqual((report["status"], report["days"], report["received"]),
                             ("Missing", 7, None))

    def test_end_of_due_date(self):
        report, = classify([row(due="2025-04-12")], CUTOFF)
        self.assertEqual((report["status"], report["days"]), ("Missing", 0))

    def test_no_due_reports(self):
        result = metrics(classify([row(due="2025-04-13")], CUTOFF))
        self.assertEqual(result["expected"], 0)
        self.assertIsNone(result["completeness"])
        self.assertIsNone(result["timeliness"])

    def test_duplicate_key(self):
        with self.assertRaises(ValueError):
            classify([row(), row("2025-04-03")], CUTOFF)

    def test_march_snapshot(self):
        with (DATA / "synthetic_reports.csv").open() as file:
            reports = classify(csv.DictReader(file), CUTOFF)
        march = [r for r in reports if r["period"] == "2025-03"]
        self.assertEqual(metrics(march), dict(expected=12, received=10, missing=2,
                                              late=2, completeness=10/12, timeliness=8/12))

    def test_published_records(self):
        with (DATA / "evidence.csv").open(encoding="utf-8") as file:
            papers = list(csv.DictReader(file))
        self.assertCountEqual([p["pmid"] for p in papers], list(SELECTION))
        for p in papers:
            self.assertEqual(p["url"], f'https://pubmed.ncbi.nlm.nih.gov/{p["pmid"]}/')
            self.assertTrue(all(p.values()))
