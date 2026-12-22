import os
import sys
import unittest
from datetime import date

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from openrun import races

SAMPLE = os.path.join(ROOT, "examples", "races.json")
TODAY = date(2026, 12, 23)


class LoadTests(unittest.TestCase):
    def test_reads_the_sample(self):
        self.assertEqual(len(races.load(SAMPLE)), 4)

    def test_accepts_a_bare_list(self):
        import json
        import tempfile

        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as handle:
            json.dump([{"id": "x", "name": "X", "date": "2027-01-01", "city": "Pune",
                        "state": "Maharashtra", "distances": [10], "url": "https://example.com"}], handle)
            path = handle.name
        try:
            self.assertEqual(len(races.load(path)), 1)
        finally:
            os.unlink(path)


class ValidateTests(unittest.TestCase):
    def test_sample_is_clean(self):
        self.assertEqual(races.validate(races.load(SAMPLE)), [])

    def test_catches_missing_fields_and_bad_dates(self):
        broken = [{"id": "Bad Id", "name": "X", "date": "17-01-2027", "distances": []}]
        problems = races.validate(broken)
        joined = " ".join(problems)
        self.assertIn("city", joined)
        self.assertIn("state", joined)
        self.assertIn("url", joined)
        self.assertIn("is not a YYYY-MM-DD date", joined)
        self.assertIn("at least 1 item", joined)
        self.assertIn("does not match", joined)

    def test_catches_duplicate_ids(self):
        race = {"id": "same", "name": "A", "date": "2027-01-01", "city": "Pune",
                "state": "Maharashtra", "distances": [10], "url": "https://example.com"}
        problems = races.validate([race, dict(race)])
        self.assertTrue(any("also used by" in problem for problem in problems))

    def test_catches_registration_after_the_race(self):
        race = {"id": "late", "name": "A", "date": "2027-01-01", "city": "Pune",
                "state": "Maharashtra", "distances": [10], "url": "https://example.com",
                "registration_closes": "2027-01-10"}
        problems = races.validate([race])
        self.assertTrue(any("closes after" in problem for problem in problems))


class FilterTests(unittest.TestCase):
    def test_upcoming_window(self):
        picked = races.upcoming(races.load(SAMPLE), today=TODAY, within_days=120)
        self.assertEqual([race["id"] for race in picked],
                         ["pune-riverside-10k", "deccan-half-marathon", "western-ghats-trail-25k"])

    def test_narrow_window(self):
        picked = races.upcoming(races.load(SAMPLE), today=TODAY, within_days=30)
        self.assertEqual(len(picked), 1)

    def test_past_races_drop_out(self):
        picked = races.upcoming(races.load(SAMPLE), today=TODAY, within_days=365)
        self.assertNotIn("city-marathon-sample", [race["id"] for race in picked])

    def test_days_until(self):
        race = {"date": "2027-01-17"}
        self.assertEqual(races.days_until(race, today=TODAY), 25)

    def test_duplicates(self):
        first = {"id": "a", "name": "Pune 10K", "date": "2027-01-17", "city": "Pune"}
        second = {"id": "b", "name": "pune 10k", "date": "2027-01-17", "city": "pune"}
        self.assertEqual(len(races.duplicates([first, second])), 1)
        self.assertEqual(races.duplicates([first]), [])


if __name__ == "__main__":
    unittest.main()
