import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from check_lyrics import check, template
from check_staging import topic


class LyricsTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.srt = Path(tmp.name) / "test.srt"
        self.srt.write_text("1\n00:00:00,000 --> 00:00:01,800\n甲\n\n"
                            "2\n00:00:01,800 --> 00:00:03,000\n乙", encoding="utf-8-sig")
        self.data = template(self.srt)
        self.data["core"] = "等待变成独处"
        for j, row in enumerate(self.data["cues"]):
            row.update(section="主歌", voice="第一人称回忆", meaning=["期待","离开"][j],
                       action=["搬椅子","坐下"][j], result=["并排","独坐"][j],
                       shots=[[1, 2], [2]][j])

    def verify(self):
        return check(self.data, self.srt, [0, 1], 3)

    def test_shared_shot(self):
        topic(dict(source="lyrics", value=self.data["core"]))
        self.assertEqual(self.verify(), 2)

    def test_missing(self):
        self.data["cues"].pop()
        with self.assertRaises(ValueError):
            self.verify()

    def test_wrong_time(self):
        self.data["cues"][1]["shots"] = [1]
        with self.assertRaises(ValueError):
            self.verify()

    def test_empty_meaning(self):
        self.data["cues"][0]["meaning"] = ""
        with self.assertRaises(ValueError):
            self.verify()

    def test_changed_srt(self):
        self.srt.write_text(self.srt.read_text(encoding="utf-8-sig").replace("乙","丙"),encoding="utf8")
        with self.assertRaises(ValueError):
            self.verify()
