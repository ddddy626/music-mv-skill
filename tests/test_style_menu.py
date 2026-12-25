import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import style_menu as sm


class MenuTest(unittest.TestCase):
    def test_options(self):
        self.assertEqual([s["id"] for s in sm.STYLES], [f"{i:02}" for i in range(1, 8)])
        self.assertEqual(len(sm.menu().splitlines()), 8)
        doc = (ROOT / "references/styles-and-transitions.md").read_text(encoding="utf8")
        for s in sm.STYLES:
            for field in ("name", "summary", "art", "motion", "review"):
                self.assertTrue(s[field])
                self.assertIn(s[field], doc)
            for answer in (s["id"], str(int(s["id"])), s["name"]):
                self.assertEqual(sm.select(answer), s)

    def test_normalization(self):
        for answer, code in [("０３","03"), ("水彩","04"), ("rIso","07"),
                             ("立体书","06"), ("纸艺拼贴","02")]:
            self.assertEqual(sm.select(answer)["id"], code)

    def test_no_automatic_choice(self):
        for answer in ("", "0", "8", "全自动", "学生时代", "水墨+像素"):
            with self.assertRaises(ValueError):
                sm.select(answer)
        with self.assertRaisesRegex(ValueError, "02.*06"):
            sm.select("纸艺")
