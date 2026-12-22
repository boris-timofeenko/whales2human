"""Clock, coverage and leakage checks using synthetic data."""

import io
import sys
import unittest
from contextlib import redirect_stdout
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from speed_swing import cases, swings
from repeated_buzz import Tag


def tag(start):
    rows = np.arange(20)
    return Tag(start + rows * 60, rows, 100. + rows**2, rows + 1.,
               np.zeros(20), np.ones(20, dtype=bool))


class ForecastTests(unittest.TestCase):
    def setUp(self):
        self.a, self.b = tag(-30), tag(0)
        self.a.buzz[9] = 1

    def decision(self):
        with redirect_stdout(io.StringIO()):
            df = cases({"a": self.a, "b": self.b}, {"pair": ("a", "b")})
        return df.loc[(df.B == "b") & (df.row == 10)]

    def test_magnitude(self):
        self.assertEqual(list(swings([100., 120., 100.])), [0.])
        self.assertEqual(list(swings([100., 105., 130.])), [20.])

    def test_boundary_and_missing_flag(self):
        rec = self.decision().iloc[0]
        self.assertEqual((rec.lag, rec.cue_row, rec.x), (30, 9, 1))
        self.a.time -= 59
        self.assertEqual(self.decision().iloc[0].lag, 89)
        self.a.time -= 1
        rec = self.decision().iloc[0]
        self.assertEqual((rec.lag, rec.cue_row, rec.x), (30, 10, 0))
        self.a.buzz[10] = np.nan
        self.assertTrue(self.decision().empty)

    def test_future_changes_only_outcome_and_decoy(self):
        before = self.decision().iloc[0]
        for device in [self.a, self.b]:
            device.buzz[10:] = 1
            device.strokes[10:] = 777
            device.depth[11:] = 321
        after = self.decision().iloc[0]
        for key in ("H_inputs", "C_inputs", "x", "cue_row", "pre"):
            self.assertEqual(before[key], after[key])
        self.assertNotEqual(before.y, after.y)
        self.assertEqual((before.future, after.future), (0, 1))
        self.a.use[14] = False
        self.assertTrue(np.isnan(self.decision().iloc[0].future))
        self.b.use[12] = False
        self.assertTrue(self.decision().empty)


if __name__ == "__main__":
    unittest.main()
