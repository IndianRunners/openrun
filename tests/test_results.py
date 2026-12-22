import os
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from openrun import results

SAMPLE = os.path.join(ROOT, "examples", "results-10k.csv")


class LoadTests(unittest.TestCase):
    def test_reads_the_sample(self):
        rows = results.load(SAMPLE)
        self.assertEqual(len(rows), 14)

    def test_times_are_seconds(self):
        rows = results.load(SAMPLE)
        winner = min((row for row in rows if row["status"] == "FINISHED"), key=lambda row: row["chip_s"])
        self.assertEqual(winner["chip_s"], 36 * 60 + 58)

    def test_non_finishers_have_no_time(self):
        rows = results.load(SAMPLE)
        dns = [row for row in rows if row["status"] == "DNS"]
        self.assertEqual(len(dns), 1)
        self.assertIsNone(dns[0]["chip_s"])

    def test_missing_column_is_an_error(self):
        with tempfile.NamedTemporaryFile("w", suffix=".csv", delete=False) as handle:
            handle.write("bib,name\n1,A\n")
            path = handle.name
        try:
            with self.assertRaises(ValueError):
                results.load(path)
        finally:
            os.unlink(path)

    def test_duplicate_bib_is_an_error(self):
        with tempfile.NamedTemporaryFile("w", suffix=".csv", delete=False) as handle:
            handle.write("bib,name,chip_time\n1,A,40:00\n1,B,41:00\n")
            path = handle.name
        try:
            with self.assertRaises(ValueError):
                results.load(path)
        finally:
            os.unlink(path)


class RankTests(unittest.TestCase):
    def setUp(self):
        self.rows, self.summary = results.load_and_rank(SAMPLE)

    def test_winner(self):
        winner = next(row for row in self.rows if row["overall_rank"] == 1)
        self.assertEqual(winner["name"], "Arjun Kulkarni")
        self.assertEqual(winner["category_rank"], 1)

    def test_ranks_are_dense_and_ordered(self):
        ranks = sorted(row["overall_rank"] for row in self.rows if row["overall_rank"])
        self.assertEqual(ranks, list(range(1, 13)))

    def test_gender_ranks_restart(self):
        women = [row for row in self.rows if row["gender"] == "F" and row["gender_rank"]]
        self.assertEqual(min(row["gender_rank"] for row in women), 1)
        self.assertEqual(len(women), 6)

    def test_category_rank_within_category(self):
        for row in self.rows:
            if row["category_rank"] is None:
                continue
            same = [r for r in self.rows if r["category"] == row["category"] and r["category_rank"]]
            self.assertEqual(
                row["category_rank"],
                sum(1 for r in same if r["chip_s"] < row["chip_s"]) + 1,
            )

    def test_non_finishers_unranked(self):
        for row in self.rows:
            if row["status"] != "FINISHED":
                self.assertIsNone(row["overall_rank"])
                self.assertIsNone(row["category_rank"])

    def test_summary(self):
        self.assertEqual(self.summary["entries"], 14)
        self.assertEqual(self.summary["finishers"], 12)
        self.assertEqual(self.summary["starters"], 13)
        self.assertEqual(self.summary["fastest"], "36:58")
        self.assertEqual(self.summary["fastest_name"], "Arjun Kulkarni")


if __name__ == "__main__":
    unittest.main()
