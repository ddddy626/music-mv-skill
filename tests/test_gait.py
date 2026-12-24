import json
import shutil
import subprocess
import sys
import unittest
from pathlib import Path

scripts = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(scripts))
from check_gait import check


@unittest.skipUnless(shutil.which("node"), "Node required for solver fixtures")
class GaitTests(unittest.TestCase):
    def setUp(self):
        js = """
        const g=require('./gait.cjs')
        console.log(JSON.stringify([true,false].map(run =>
          Array.from({length:120},(_,frame) => {
            let travel=frame*(run?2:1)
            return {frame,travel,run,...g(travel,run)}
          }))))
        """
        self.run_rows, self.walk = json.loads(subprocess.check_output(
            ["node", "-e", js], cwd=scripts))

    def test_valid(self):
        result = check({"r": self.run_rows, "w": self.walk})
        self.assertTrue(result["r"]["flight"])
        self.assertFalse(result["w"]["flight"])

    def test_slide(self):
        self.run_rows[1]["travel"] += 1
        for k in ("L", "R"):
            self.run_rows[1][k]["sole"][0] += 1
        with self.assertRaisesRegex(ValueError, "滑动"):
            check({"r": self.run_rows})

    def test_stretch(self):
        self.run_rows[1]["L"]["knee"][0] += 8
        with self.assertRaisesRegex(ValueError, "腿长"):
            check({"r": self.run_rows})

    def test_same_leg(self):
        for r in self.run_rows:
            if r["R"]["down"]:
                r["R"], r["L"] = r["L"], r["R"]
        with self.assertRaisesRegex(ValueError, "同侧"):
            check({"r": self.run_rows})

    def test_ground(self):
        self.walk[2]["L"]["sole"][1] = 3
        with self.assertRaisesRegex(ValueError, "穿地"):
            check({"w": self.walk})

    def test_missing(self):
        with self.assertRaises(ValueError):
            check({})
        del self.walk[2]
        with self.assertRaisesRegex(ValueError, "连续"):
            check({"w": self.walk})
