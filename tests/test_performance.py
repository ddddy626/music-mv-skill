import json
import re
import sys
import unittest
from pathlib import Path

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root / "scripts"))
import check_performance
import review_gate


class Director(unittest.TestCase):
    def setUp(self):
        s = (root / "references/performance.md").read_text(encoding="utf8")
        self.plan = json.loads(s.split("```json")[1].split("```")[0])

    def test_valid(self):
        self.assertEqual(check_performance.check(self.plan, {"A": [1]}), 1)

    def test_missing(self):
        with self.assertRaises(ValueError):
            check_performance.check(self.plan, {"A": [1, 2]})

    def test_locomotion_only(self):
        for b, v in zip(self.plan[0]["beats"], ("walk", "run", "walk")):
            b["verb"] = v
        with self.assertRaises(ValueError):
            check_performance.check(self.plan, {"A": [1]})

    def test_time(self):
        self.plan[0]["beats"][1]["frame"] = 60
        with self.assertRaises(ValueError):
            check_performance.check(self.plan, {"A": [1]})

    def test_chain(self):
        stages = sorted((root / "skills").glob("*/SKILL.md"))
        self.assertEqual([s.parent.name.split("-")[0].upper() for s in stages], review_gate.ROUTES)
        for a, b in zip(stages, stages[1:]):
            self.assertIn("../" + b.parent.name + "/SKILL.md", a.read_text(encoding="utf8"))
