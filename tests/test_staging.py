import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from check_staging import check


class StagingTests(unittest.TestCase):
    def setUp(self):
        self.cast = {"A": [1]}
        self.actors = [
            dict(frame=i, head=[15, 5], feet=[[11, 80], [23, 80]],
                 arms=[[[9, 21], [6, 29], [3, 35]], [[21, 21], [26, 32], [25, 38]]])
            for i in range(3)]
        self.motion = [dict(frame=i, p=[i*5, 30], nose=[60, 30], tail=[20, 30])
                       for i in range(3)]
        self.data = dict(theme=dict(source="creator", value="山城"),
                         size=[100, 90], actors={"1-A": self.actors},
                         moving=["whale"], motion={"whale": self.motion})

    def test_valid(self):
        self.assertEqual(check(self.data, self.cast)["appearances"], 1)

    def test_no_invented_theme(self):
        self.data["theme"]["source"] = "model"
        with self.assertRaises(ValueError):
            check(self.data, self.cast)

    def test_reverse_whale(self):
        self.motion[1]["nose"] = [5, 30]
        with self.assertRaisesRegex(ValueError, "方向"):
            check(self.data, self.cast)

    def test_arms(self):
        self.actors[1]["arms"].pop()
        with self.assertRaisesRegex(ValueError, "手臂"):
            check(self.data, self.cast)

    def test_crop(self):
        self.actors[2]["feet"][0][1] = 120
        with self.assertRaisesRegex(ValueError, "越界"):
            check(self.data, self.cast)

    def test_missing_track(self):
        self.data["motion"] = {}
        with self.assertRaises(ValueError):
            check(self.data, self.cast)

    def test_gaps(self):
        self.actors.pop(1)
        with self.assertRaisesRegex(ValueError, "帧序"):
            check(self.data, self.cast)
