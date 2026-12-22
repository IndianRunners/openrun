import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from openrun import gpx

SAMPLE = os.path.join(ROOT, "examples", "sample.gpx")


class DistanceTests(unittest.TestCase):
    def test_one_degree_of_longitude_at_the_equator(self):
        metres = gpx.haversine_m({"lat": 0.0, "lon": 0.0}, {"lat": 0.0, "lon": 1.0})
        self.assertAlmostEqual(metres, 111195, delta=50)

    def test_total_distance(self):
        points = gpx.load_points(SAMPLE)
        self.assertEqual(len(points), 181)
        self.assertAlmostEqual(gpx.total_distance_m(points) / 1000.0, 4.992, places=2)


class ElevationTests(unittest.TestCase):
    def test_ignores_noise(self):
        points = [{"ele": value} for value in (100, 100.5, 100.2, 100.6, 100.1)]
        self.assertEqual(gpx.elevation_gain_m(points, threshold_m=2.0), 0)

    def test_counts_a_climb(self):
        points = [{"ele": value} for value in (100, 102, 105, 108, 106)]
        self.assertEqual(gpx.elevation_gain_m(points, threshold_m=2.0), 8)

    def test_counts_a_gentle_climb(self):
        # many small rises that add up: 40 steps of 0.5 m is 20 m of climbing
        points = [{"ele": 100 + 0.5 * step} for step in range(41)]
        self.assertEqual(gpx.elevation_gain_m(points, threshold_m=2.0), 20)

    def test_sample_has_some_climb(self):
        self.assertGreater(gpx.summarise(SAMPLE)["elevation_gain_m"], 0)


class SummariseTests(unittest.TestCase):
    def setUp(self):
        self.summary = gpx.summarise(SAMPLE)

    def test_shape(self):
        for key in ("distance_km", "elevation_gain_m", "duration", "moving", "avg_pace", "splits"):
            self.assertIn(key, self.summary)

    def test_duration_and_pace(self):
        self.assertEqual(self.summary["duration"], "29:57")
        self.assertEqual(self.summary["avg_pace"], "6:00/km")

    def test_splits_cover_the_run(self):
        splits = self.summary["splits"]
        self.assertEqual(len(splits), 5)
        self.assertEqual(splits[0]["km"], 1)
        self.assertAlmostEqual(sum(row["split_s"] for row in splits), self.summary["duration_s"], delta=1)

    def test_moving_time_matches_elapsed_without_stops(self):
        self.assertAlmostEqual(self.summary["moving_s"], self.summary["duration_s"], delta=1)

    def test_stops_are_not_moving_time(self):
        points = gpx.load_points(SAMPLE)
        stopped = gpx.moving_time_s(points, max_gap_s=5)
        self.assertLess(stopped, self.summary["duration_s"])

    def test_missing_file(self):
        with self.assertRaises(OSError):
            gpx.summarise(os.path.join(ROOT, "examples", "nope.gpx"))


if __name__ == "__main__":
    unittest.main()
