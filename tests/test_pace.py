import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from openrun import pace


class ParseTimeTests(unittest.TestCase):
    def test_minutes_and_seconds(self):
        self.assertEqual(pace.parse_time("42:30"), 42 * 60 + 30)

    def test_hours(self):
        self.assertEqual(pace.parse_time("1:02:30"), 3600 + 150)

    def test_plain_seconds(self):
        self.assertEqual(pace.parse_time("95"), 95)

    def test_fraction(self):
        self.assertAlmostEqual(pace.parse_time("1:02:30.5"), 3750.5)

    def test_rejects_junk(self):
        for junk in ("", "abc", "1:2:3:4"):
            with self.assertRaises(ValueError):
                pace.parse_time(junk)


class FormatTimeTests(unittest.TestCase):
    def test_round_trip(self):
        for text in ("5:00", "42:30", "1:02:30", "3:59:59"):
            self.assertEqual(pace.format_time(pace.parse_time(text)), text)

    def test_rounds_seconds(self):
        self.assertEqual(pace.format_time(3749.6), "1:02:30")

    def test_negative_rejected(self):
        with self.assertRaises(ValueError):
            pace.format_time(-1)


class DistanceTests(unittest.TestCase):
    def test_named(self):
        self.assertEqual(pace.parse_distance("10k"), 10.0)
        self.assertAlmostEqual(pace.parse_distance("hm"), 21.0975)
        self.assertAlmostEqual(pace.parse_distance("marathon"), 42.195)

    def test_units(self):
        self.assertAlmostEqual(pace.parse_distance("42195m"), 42.195)
        self.assertAlmostEqual(pace.parse_distance("21.1km"), 21.1)
        self.assertAlmostEqual(pace.parse_distance("13.1mi"), 21.08, places=2)

    def test_bare_number_is_km(self):
        self.assertEqual(pace.parse_distance("12.5"), 12.5)

    def test_rejects_junk(self):
        with self.assertRaises(ValueError):
            pace.parse_distance("fast")


class PaceMathsTests(unittest.TestCase):
    def test_pace_text(self):
        self.assertEqual(pace.pace_text(2550, 10), "4:15/km")

    def test_speed(self):
        self.assertAlmostEqual(pace.speed_kmh(3600, 10), 10.0)

    def test_riegel_known_value(self):
        # 42:30 for 10 km predicts about 1:33:46 for a half
        predicted = pace.riegel(2550, 10, 21.0975)
        self.assertEqual(pace.format_time(predicted), "1:33:46")

    def test_riegel_rejects_zero(self):
        with self.assertRaises(ValueError):
            pace.riegel(2550, 0, 10)

    def test_splits_count(self):
        rows = pace.splits(2550, 10)
        self.assertEqual(len(rows), 10)
        self.assertEqual(rows[0]["split"], "4:15")
        self.assertEqual(rows[-1]["elapsed"], "42:30")

    def test_splits_partial_last(self):
        rows = pace.splits(1500, 5.5, unit_km=1.0)
        self.assertEqual(len(rows), 6)
        self.assertAlmostEqual(rows[-1]["unit_km"], 0.5)

    def test_splits_reject_bad_distance(self):
        with self.assertRaises(ValueError):
            pace.splits(100, 0)


if __name__ == "__main__":
    unittest.main()
