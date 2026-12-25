"""Print the creator-facing question or retrieve one selected style."""
import argparse
import sys
import json
import unicodedata
from pathlib import Path

STYLES = json.loads((Path(__file__).resolve().parents[1] / "references" /
                     "styles.json").read_text(encoding="utf8"))
ALIASES = {
    "01": ["像素", "像素风", "RPG", "像素游戏"],
    "02": ["纸艺拼贴", "拼贴", "纸艺拼贴绘本"],
    "03": ["水墨", "水墨风"],
    "04": ["蜡笔", "水彩", "蜡笔绘本", "水彩绘本", "蜡笔水彩绘本"],
    "05": ["皮影", "皮影戏"],
    "06": ["立体书", "纸艺立体书"],
    "07": ["孔版印刷", "Risograph", "Riso"],
}


def normalize(value):
    return "".join(unicodedata.normalize("NFKC", value).casefold().split())


def menu():
    return "\n".join(["这支 MV 想用哪种画风？回复编号或名称即可，也可以描述自己的画风或发参考图。"] +
                     [f"{s['id']} {s['name']} · {s['summary']}" for s in STYLES])


def select(answer):
    key = normalize(answer)
    if key in ("纸艺", "纸艺风"):
        raise ValueError("想选 02 纸艺拼贴绘本，还是 06 纸艺立体书？")
    for s in STYLES:
        names = [s["id"], str(int(s["id"])), s["name"], *ALIASES[s["id"]]]
        if key in map(normalize, names):
            return s
    raise ValueError("未匹配单项。请核对编号，或按用户原话记录自定义画风或混搭要求。")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("answer", nargs="*")
    args = parser.parse_args()
    try:
        print(json.dumps(select(" ".join(args.answer)), ensure_ascii=False, indent=2)
              if args.answer else menu())
    except ValueError as exc:
        parser.error(str(exc))
