"""Cross-check archived paper values, coverage, and build determinism."""

from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from xml.etree import ElementTree

import numpy as np
from prepare import totals
from reproduce import HERE, build, read


class Reproduction(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        temp = TemporaryDirectory()
        cls.addClassCleanup(temp.cleanup)
        cls.folder = Path(temp.name)
        cls.out = build(cls.folder)

    def test_case_totals(self):
        self.assertEqual(totals({1: (7, 7), 2: (7, 7), 3: (4, 4)}),
                         dict(pairs=3, signed=0, paired=0, cross=12, same=12))

    def test_missing_scores(self):
        row = totals({1: (4, 5), 2: (7, None), 3: (4, 1)})
        self.assertEqual(row, dict(pairs=2, signed=-2, paired=4, cross="", same=""))
        self.assertRaises(ValueError, totals, {i: (None, 1) for i in range(3)})

    def test_sample(self):
        rows = read("scenario_totals")
        self.assertEqual(len(rows), 320)
        self.assertEqual(sum(int(r[a+"_pairs"]) for r in rows for a in ("visible", "shared")), 1918)
        self.assertEqual(len(read("rescoring_totals"))*12, 768)
        self.assertEqual([r["n"] for r in self.out["comparisons"]], [160]*3+[159]*3)
        self.assertTrue(all(r["n"] == 160 for r in self.out["directional"]))

    def test_registered_shifts(self):
        rows = self.out["directional"]
        np.testing.assert_allclose([r["estimate"] for r in rows],
                                   [.06875, .0229166667, .003125, -.11875], atol=1e-9)
        np.testing.assert_allclose([r["holm_p"] for r in rows],
                                   [.0002, .5599, .8408, .0098], atol=.00005)

    def test_revised_table_eight(self):
        rows = self.out["comparisons"]
        np.testing.assert_allclose([[r[x] for x in ("gap_reduction","lower_95","upper_95")]
                                    for r in rows],
                                   [[.202,.133,.279],[-.054,-.144,.040],[-.081,-.167,.002],
                                    [.254,.189,.319],[.124,.052,.197],[.036,-.029,.099]],
                                   atol=.000501)

    def test_matched_rescoring(self):
        rows = self.out["rescoring"]
        np.testing.assert_allclose([r["change"] for r in rows],
                                   [0,.167,.083,-.177,-.219,-.260], atol=.000501)
        target = rows[-1]
        np.testing.assert_allclose([target[k] for k in ("joint","single","lower_95",
                                    "upper_95","leave_one_out_min","leave_one_out_max")],
                                   [.177,-.083,-.438,-.094,-.290,-.215], atol=.000501)
        self.assertTrue(all(r["n"] == 32 for r in rows))

    def test_agreement(self):
        approval, support = self.out["agreement"]
        self.assertEqual((approval["exact"], approval["within_one"]), (81,126))
        self.assertAlmostEqual(approval["linear_kappa"], .714, places=3)
        self.assertAlmostEqual(support["linear_kappa"], .616, places=3)
        self.assertEqual([r["consensus"] for r in self.out["adjudication"]], [6,3])
        self.assertTrue(all(r["n"] == 16 and r["low"] < 0 < r["high"]
                            for r in self.out["human_effects"]))

    def test_rebuild(self):
        for file in self.folder.rglob("*"):
            if file.is_file():
                if file.suffix == ".svg":
                    ElementTree.parse(file)
                self.assertEqual(file.read_bytes(), (HERE / file.relative_to(self.folder)).read_bytes())


if __name__ == "__main__":
    unittest.main()
