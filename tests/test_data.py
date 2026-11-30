"""Check boundary cases and validate the complete shipped 2024 flight extract."""
import calendar
import csv
import gzip
import hashlib
import json
import unittest
from collections import Counter
from datetime import date
from pathlib import Path

from scripts.prepare_data import classify, integer, scheduled_hour

ROOT = Path(__file__).resolve().parents[1]


class SourceFieldsTest(unittest.TestCase):
    def test_threshold_signed_values_and_precedence(self):
        self.assertEqual(classify(0, 0, -29), "ontime")
        self.assertEqual(classify(0, 0, 14), "ontime")
        self.assertEqual(classify(0, 0, 15), "late")
        self.assertEqual(classify(0, 1, 34), "diverted")
        self.assertEqual(classify(1, 1, 34), "cancelled")
        self.assertEqual(classify(0, 0, None), "unknown")
        self.assertEqual(classify(None, 0, 42), "unknown")
        self.assertEqual(classify(0, None, 42), "unknown")
        with self.assertRaises(ValueError):
            classify(2, 0, None)

    def test_source_formats(self):
        self.assertEqual(integer("-13.00"), -13)
        self.assertIsNone(integer(""))
        self.assertEqual(scheduled_hour("0005"), 0)
        self.assertEqual(scheduled_hour("2359"), 23)
        self.assertEqual(scheduled_hour("2400"), 0)
        for bad in ("2401", "1260", "", "13.2", "-1"):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                scheduled_hour(bad)


class CompleteExtractTest(unittest.TestCase):
    def test_coverages_outcomes_and_fingerprint(self):
        manifest = json.loads((ROOT / "data/manifest.json").read_text())
        path = ROOT / "data/flights.csv.gz"
        monthly_origins, outcomes, dates = Counter(), Counter(), set()
        record_errors = []
        with gzip.open(path, "rt", encoding="utf-8") as stream:
            for number, row in enumerate(csv.DictReader(stream), start=2):
                day, outcome = row["date"], row["outcome"]
                dates.add(day)
                monthly_origins[int(day[5:7]), row["origin"]] += 1
                outcomes[outcome] += 1
                delay = int(row["delay"]) if row["delay"] else None
                valid = (
                    outcome in manifest["outcomes"] and (0 <= int(row["hour"]) < 24)
                    and bool(row["carrier"]) and bool(row["dest"])
                    and ((outcome == "late" and delay is not None and delay >= 15)
                         or (outcome == "ontime" and delay is not None and delay < 15)
                         or (outcome in ("diverted", "cancelled", "unknown") and delay is None))
                    and (not row["cancel_code"] or (row["cancel_code"] in ("A", "B", "C", "D") and outcome == "cancelled"))
                )
                if not valid and len(record_errors) < 10:
                    record_errors.append(number)
        self.assertEqual(record_errors, [])
        self.assertEqual(dict(manifest["outcomes"]), {s: outcomes[s] for s in manifest["outcomes"]})
        self.assertEqual(sum(outcomes.values()), manifest["retained_rows"])
        self.assertEqual(sum(m["national_rows"] for m in manifest["months"]), manifest["national_rows"])
        self.assertEqual({m["month"] for m in manifest["months"]}, set(range(1, 13)))
        self.assertEqual({date.fromisoformat(t).year for t in dates}, {2024})
        self.assertEqual(len(dates), 366)
        for month in manifest["months"]:
            m = month["month"]
            self.assertEqual(month["dates"], calendar.monthrange(2024, m)[1])
            self.assertEqual(set(month["origins"]), {"LGA", "EWR", "JFK"})
            for origin, count in month["origins"].items():
                self.assertEqual(monthly_origins[m, origin], count)
        with path.open("rb") as stream:
            self.assertEqual(hashlib.file_digest(stream, "sha256").hexdigest(), manifest["csv_gzip_sha256"])


if __name__ == "__main__":
    unittest.main()
