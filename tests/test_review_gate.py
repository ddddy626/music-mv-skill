import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import review_gate as gate


class ReviewTests(unittest.TestCase):
    def setUp(self):
        self.m = {"video_sha256": "video", "frames": {"1": {}, "2": {}},
                  "cast": {"A": [1, 2]}, "cuts": [0, 2], "pairs": [], "subtitles": True}
        self.qa = {"loudness": {"passed": True},
                   "motion": {"status": "analyzed", "static_segments": []},
                   "sharpness": {"status": "analyzed", "passed": True},
                   "lyrics": {"total_srt_lines": 2, "extracted_count": 2}}
        self.rep = {"shots": 2, "pairs_checked": 1, "candidates": []}
        self.r = gate.template(self.m)
        self.r.update(reviewer="tester", silent_story="拾起车票后追车", no_reuse=True,
                      sync_note="车门闭合贴重拍", reference_note="逆光剪影符合色稿")
        for shot in self.r["shots"].values():
            shot.update({"pass": True, "observation": "手指压住车票边缘"})
        self.r["actors"]["A"].update({"pass": True, "continuity": "右手持续握票"})
        for key, (maximum, _) in gate.RUBRIC.items():
            self.r["scores"][key].update(points=maximum, shots=[1], reason="票根可辨",
                                          improvement="保留手部亮边")

    def decision(self):
        return gate.evaluate(self.m, self.r, self.qa, self.rep)

    def test_specialist_routes(self):
        for route in ("05B", "07B", "10B", "10", "unknown", None):
            with self.subTest(route=route):
                self.r["shots"]["1"].update({"pass": False, "route": route, "fix": "重审"})
                decision = self.decision()
                self.assertFalse(decision["passed"])
                expected = "12" if route in ("unknown", None) else route
                self.assertEqual([issue["route"] for issue in decision["issues"]], [expected])

    def test_boundaries(self):
        for key, (maximum, _) in gate.RUBRIC.items():
            self.r["scores"][key]["points"] = maximum * .85
        self.assertTrue(self.decision()["passed"])
        self.r["scores"]["场景美术"]["points"] -= .01
        self.assertFalse(self.decision()["passed"])

    def test_floor(self):
        self.r["scores"]["角色美术"]["points"] = 11.25
        self.assertTrue(self.decision()["passed"])
        self.r["scores"]["角色美术"]["points"] = 11.24
        self.assertIn("角色美术", self.decision()["below_minimum"])

    def test_invalid_points(self):
        for x in (-1, 16, float("nan"), True, None, "15"):
            self.r["scores"]["角色美术"]["points"] = x
            self.assertFalse(self.decision()["passed"])

    def test_evidence(self):
        self.r["scores"]["故事情节"]["shots"] = [3]
        self.assertFalse(self.decision()["passed"])

    def test_missing_shot(self):
        del self.r["shots"]["2"]
        self.assertFalse(self.decision()["passed"])

    def test_actor(self):
        self.r["actors"]["A"]["shots"] = [1]
        self.assertFalse(self.decision()["passed"])

    def test_duplicate_pair(self):
        self.rep["candidates"] = [{"shots": [1, 2]}]
        self.m["pairs"] = ["1-2"]
        self.assertFalse(self.decision()["passed"])
        self.r["pairs"]["1-2"] = dict(distinct=True, reason="相似墙面，动作和道具不同")
        self.assertTrue(self.decision()["passed"])
        self.r["no_reuse"] = False
        self.assertFalse(self.decision()["passed"])

    def test_technical_failures(self):
        for field, key, value in [("motion", "static_segments", [1]),
                                  ("sharpness", "passed", False),
                                  ("lyrics", "extracted_count", 1),
                                  ("loudness", "passed", False)]:
            previous = self.qa[field][key]
            self.qa[field][key] = value
            self.assertFalse(self.decision()["passed"])
            self.qa[field][key] = previous

    def test_bad_cuts(self):
        for cuts in ([1], [], [0, 0], [0, 5], [0, float("nan")]):
            with self.assertRaises(ValueError):
                gate.check_inputs(cuts, {}, 5)

    def test_failed_acting(self):
        actor = self.r["actors"]["A"]
        actor.update({"pass": False, "fix": "纠正滑步"})
        result = self.decision()
        self.assertFalse(result["passed"])
        self.assertEqual(result["issues"][0]["route"], "10")

    def test_failed_shot(self):
        self.r["shots"]["2"].update({"pass": False, "route": "08", "fix": "移开柱子"})
        self.assertEqual(self.decision()["issues"][0]["route"], "08")

    def test_changed_evidence(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            video = root / "mv.mp4"
            video.write_bytes(b"v1")
            self.m["video_sha256"] = gate.digest(video)
            for key in self.m["frames"]:
                path = root / f"shot-{int(key):04}.png"
                path.write_bytes(b"first")
                self.m["frames"][key] = dict(file=path.name, sha256=gate.digest(path))
            gate.write(root / "manifest.json", self.m)
            path.write_bytes(b"changed")
            with self.assertRaisesRegex(ValueError, "证据已更改"):
                gate.verify(root, video)

    def test_different_render(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            gate.write(root / "manifest.json", self.m)
            path = root / "version.mp4"
            path.write_bytes(b"different")
            with self.assertRaisesRegex(ValueError, "视频已更改"):
                gate.verify(root, path)


if __name__ == "__main__":
    unittest.main()
