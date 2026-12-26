import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class PixelCastTest(unittest.TestCase):
    def setUp(self):
        self.spec = json.loads((ROOT / "references/pixel-cast.json").read_text(encoding="utf8"))

    def test_grid(self):
        w, h = self.spec["grid"]
        rows = self.spec["neutralRowsInclusive"]
        start, end = rows["head"]
        cursor = start
        for part in ("head", "torso", "legs", "shoes"):
            a, b = rows[part]
            self.assertEqual(a, cursor)
            self.assertLessEqual(a, b)
            cursor = b + 1
        self.assertTrue(0 <= start < cursor <= h)
        self.assertTrue(2.3 <= (cursor - start) / (end - start + 1) <= 2.7)
        self.assertTrue(0 < self.spec["shoulderWidth"] < self.spec["headWidth"] <= w)

    def test_pixel_style(self):
        self.assertTrue(self.spec["integerScale"])
        self.assertEqual(self.spec["sampling"], "nearest")
        self.assertEqual(self.spec["outline"], 1)
        self.assertEqual(self.spec["eyeSize"], [2, 2])
        for color in self.spec["palette"].values():
            self.assertRegex(color, r"^#[a-fA-F0-9]{6}$")
        for stage in ("03","06","06c","07","07b","07c","10c","11","12"):
            file = next((ROOT / "skills").glob(stage + "-*/SKILL.md"))
            self.assertIn("../../references/pixel-cast.md", file.read_text(encoding="utf8"))
