"""Build a blank cue sheet, then validate its mapping to actual shot intervals."""
import argparse
import hashlib
import json
import math
import re
from pathlib import Path


def timestamp(value):
    h, m, s, ms = map(int, re.split("[:,.]", value))
    if min(h, m, s, ms) < 0 or m >= 60 or s >= 60 or ms >= 1000:
        raise ValueError("时间码无效")
    return ((h * 60 + m) * 60 + s) * 1000 + ms


def template(srt):
    rows = []
    text = Path(srt).read_text(encoding="utf-8-sig").strip()
    for block in re.split(r"\n[ \t]*\n+", text):
        seq, span, *body = block.splitlines()
        a, b = map(timestamp, span.split("-->"))
        if not seq.isdigit() or int(seq) != len(rows)+1 or not "".join(body).strip():
            raise ValueError("字幕需从 1 连续编号且非空")
        if a >= b or (rows and a < rows[-1]["end_ms"]):
            raise ValueError("字幕重叠或时长无效")
        rows.append(dict(cue=int(seq), start_ms=a, end_ms=b, section="", voice="",
                         meaning="", action="", result="", shots=[]))
    return dict(srt_sha256=hashlib.sha256(text.encode()).hexdigest(), core="", cues=rows)


def check(data, srt, cuts, duration):
    expected = template(srt)
    if data["srt_sha256"] != expected["srt_sha256"]:
        raise ValueError("歌词版本已变，请重做对应关系")
    if not isinstance(data["core"], str) or not data["core"].strip():
        raise ValueError("缺少全曲核心理解")
    if not cuts or cuts[0] != 0 or not math.isfinite(duration) or any(
            not math.isfinite(x) or x >= y for x, y in zip(cuts, cuts[1:]+[duration])):
        raise ValueError("镜头时间无效")
    if len(data["cues"]) != len(expected["cues"]):
        raise ValueError("未覆盖全部歌词")
    for row, original in zip(data["cues"], expected["cues"]):
        label = f"歌词 {original['cue']}"
        if any(row[k] != original[k] for k in ("cue", "start_ms", "end_ms")):
            raise ValueError(label + " 时间或序号错位")
        for k in ("section", "voice", "meaning", "action", "result"):
            if not isinstance(row[k], str) or row[k].strip().lower() in ("", "-", "待定", "todo"):
                raise ValueError(label + " 缺少 " + k)
        a, b = row["start_ms"]/1000, row["end_ms"]/1000
        if b > duration + .05:
            raise ValueError(label + " 超出成片")
        ids = row["shots"]
        if not isinstance(ids, list) or not ids or any(
                type(j) is not int or not 1 <= j <= len(cuts) for j in ids) or ids != sorted(set(ids)):
            raise ValueError(label + " 镜号无效")
        for j in ids:
            end = duration if j == len(cuts) else cuts[j]
            if max(a, cuts[j-1]) >= min(b, end):
                raise ValueError(label + f" 与镜头 {j} 不相交")
    return len(data["cues"])


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("srt", type=Path)
    p.add_argument("--init", type=Path)
    p.add_argument("--mapping", type=Path)
    p.add_argument("--cuts", type=Path)
    p.add_argument("--duration", type=float)
    args = p.parse_args()
    if args.init:
        result = template(args.srt)
        with args.init.open("x", encoding="utf8") as stream:
            json.dump(result, stream, indent=2, ensure_ascii=False)
    elif args.mapping and args.cuts and args.duration:
        def read(path):
            return json.loads(path.read_text(encoding="utf-8-sig"))
        print(check(read(args.mapping), args.srt, read(args.cuts), args.duration))
    else:
        p.error("使用 --init 或同时指定 --mapping --cuts --duration")
