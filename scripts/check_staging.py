"""Validate the creator brief and per-frame staging evidence in screen pixels."""
import argparse
import json
import math
from pathlib import Path


def topic(brief):
    if brief.get("source") not in ("creator", "revision", "lyrics", "instrumental"):
        raise ValueError("来源须为歌词、纯器乐、创作者设定或已有作品")
    if not isinstance(brief.get("value"), str) or not brief["value"].strip():
        raise ValueError("缺少题材")


def point(p):
    if not isinstance(p, list) or len(p) != 2 or not all(
            type(x) in (int, float) and math.isfinite(x) for x in p):
        raise ValueError("坐标无效")
    return p


def frames(rows, key):
    if not isinstance(rows, list) or len(rows) < 2:
        raise ValueError(f"{key} 缺少连续帧")
    last = None
    for row in rows:
        f = row["frame"]
        if type(f) is not int or f < 0 or (last is not None and f != last + 1):
            raise ValueError(f"{key} 帧序中断")
        last = f
        yield row


def check(data, cast):
    topic(data["theme"])
    width, height = point(data["size"])
    if min(width, height) <= 0:
        raise ValueError("画幅无效")
    expected = {f"{s}-{a}" for a, shots in cast.items() for s in shots}
    if set(data["actors"]) != expected:
        raise ValueError("出场记录不匹配")
    if set(data["motion"]) != set(data["moving"]):
        raise ValueError("移动主体缺失")
    for key, rows in data["actors"].items():
        for row in frames(rows, key):
            label = f"{key} 帧 {row['frame']}"
            if len(row["arms"]) != 2 or len(row["feet"]) != 2:
                raise ValueError(label + " 缺少手臂或脚")
            pts = [point(row["head"])] + [point(p) for p in row["feet"]]
            for arm in row["arms"]:
                if len(arm) != 3:
                    raise ValueError(label + " 肩肘腕不完整")
                pts.extend(point(p) for p in arm)
                if min(math.dist(arm[0], arm[1]), math.dist(arm[1], arm[2])) < 1:
                    raise ValueError(label + " 手臂塌缩")
            if not all(0 <= x < width and 0 <= y < height for x, y in pts):
                raise ValueError(label + " 全身越界")
            if min(p[1] for p in pts[1:3]) <= pts[0][1]:
                raise ValueError(label + " 头脚位置异常")
    for key, rows in data["motion"].items():
        anchor = None
        segments = 0
        for row in frames(rows, key):
            x, y = point(row["p"])
            hx, hy = point(row["nose"])
            tx, ty = point(row["tail"])
            if math.hypot(hx-tx, hy-ty) < 1:
                raise ValueError(f"{key} 缺少朝向")
            if anchor is None:
                anchor = x, y
            dx, dy = x-anchor[0], y-anchor[1]
            if math.hypot(dx, dy) >= 4:
                if dx*(hx-tx) + dy*(hy-ty) <= 0:
                    raise ValueError(f"{key} 帧 {row['frame']} 运动方向与头尾不符")
                segments += 1
                anchor = x, y
        if not segments:
            raise ValueError(f"{key} 无有效位移")
    return {"appearances": len(expected), "moving": len(data["motion"])}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("staging", type=Path)
    parser.add_argument("cast", type=Path)
    args = parser.parse_args()
    print(check(*(json.loads(f.read_text(encoding="utf-8-sig"))
                  for f in (args.staging, args.cast))))
