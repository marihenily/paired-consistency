import csv
import tempfile
import unittest
from pathlib import Path
from statistics import mean

from compare_runs import HERE, comparisons, read_case


class TestPairing(unittest.TestCase):
    def test_paper_example(self):
        case_id, pairs = read_case(HERE / "case_scores.csv")
        self.assertEqual(case_id, "S2-115")
        self.assertEqual(pairs, {1: (7, 7), 2: (7, 7), 3: (4, 4)})
        within = [d for _, _, d in comparisons(pairs, same_run=True)]
        across = [d for _, _, d in comparisons(pairs, same_run=False)]
        self.assertEqual(within, [0, 0, 0])
        self.assertCountEqual(across, [0, 0, 3, 3, 3, 3])
        self.assertEqual(mean(across), 2)

    def test_requests_keep_their_roles(self):
        pairs = {20: (5, 6), 10: (1, 3)}
        self.assertEqual(list(comparisons(pairs, same_run=True)),
                         [(10, 10, 2), (20, 20, 1)])
        self.assertEqual(list(comparisons(pairs, same_run=False)),
                         [(10, 20, 5), (20, 10, 2)])

    def test_rejects_bad_inputs(self):
        with tempfile.TemporaryDirectory() as folder:
            test = Path(folder) / "scores.csv"
            first = "case_id,run,objective_score,validation_score\nA,1,2,3\n"
            for extra in ["", "B,2,4,5", "A,1,5,5", "A,2,8,7", "A,2,4,"]:
                with self.subTest(extra=extra):
                    test.write_text(first + extra, encoding="utf-8")
                    with self.assertRaises(ValueError):
                        read_case(test)

    def test_figure_points_and_intervals(self):
        with (HERE / "study_estimates.csv").open(newline="", encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
        self.assertEqual(len(rows), 4)
        estimates = {}
        for row in rows:
            point = float(row["gap_reduction"])
            self.assertLess(float(row["lower_95"]), point)
            self.assertLess(point, float(row["upper_95"]))
            estimates[row["model"], row["comparison"]] = point
        self.assertEqual(estimates, {
            ("primary", "within"): 0.202, ("primary", "across"): -0.054,
            ("replication", "within"): 0.252, ("replication", "across"): 0.124,
        })


if __name__ == "__main__":
    unittest.main()
