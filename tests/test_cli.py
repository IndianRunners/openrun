import json
import os
import subprocess
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def run(*args):
    return subprocess.run(
        [sys.executable, "-m", "openrun", *args],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )


class CliTests(unittest.TestCase):
    def test_pace_json(self):
        result = run("pace", "--time", "42:30", "--distance", "10k", "--json")
        self.assertEqual(result.returncode, 0, result.stderr)
        payload = json.loads(result.stdout)
        self.assertEqual(payload["pace_per_km"], "4:15/km")
        self.assertEqual(len(payload["splits"]), 10)

    def test_predict_json(self):
        result = run("predict", "--time", "42:30", "--from", "10k", "--to", "hm", "--json")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout)["to"]["time"], "1:33:46")

    def test_gpx_text(self):
        result = run("gpx", "examples/sample.gpx")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("4.99 km", result.stdout)

    def test_results_text(self):
        result = run("results", "examples/results-10k.csv")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("12 finishers", result.stdout)
        self.assertIn("Arjun Kulkarni", result.stdout)

    def test_races_clean_file_exits_zero(self):
        result = run("races", "examples/races.json", "--today", "2026-12-23", "--within", "120")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("no problems", result.stdout)

    def test_races_broken_file_exits_one(self):
        import tempfile

        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as handle:
            json.dump([{"id": "x", "name": "X"}], handle)
            path = handle.name
        try:
            result = run("races", path, "--today", "2026-12-23")
            self.assertEqual(result.returncode, 1)
            self.assertIn("problems:", result.stdout)
        finally:
            os.unlink(path)


if __name__ == "__main__":
    unittest.main()
