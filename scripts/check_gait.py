"""Check side-view gait samples exported by the renderer, before camera transforms."""
import argparse
import json
import math
from pathlib import Path


def check(tracks):
    if not isinstance(tracks, dict) or not tracks:
        raise ValueError("缺少步态轨迹")
    result = {}
    for name, rows in tracks.items():
        if not isinstance(rows, list) or len(rows) < 3:
            raise ValueError(f"{name} 样本不足")
        strikes, pins, lengths = [], {}, {}
        last = None
        air = False
        drift = 0
        sides = set()
        for r in rows:
            frame = r["frame"]
            def fail(reason):
                raise ValueError(f"{name} frame {frame} {reason}")
            if type(frame) is not int or type(r["run"]) is not bool:
                fail("帧或类型错误")
            if last and (frame != last["frame"] + 1 or r["run"] != last["run"]
                         or r["travel"] < last["travel"]):
                fail("帧不连续、变向或变速类型需分段")
            if not math.isfinite(r["travel"]):
                fail("位移无效")
            for key in sorted(("L", "R"), key=lambda side: r[side]["ankle"][0]):
                leg = r[key]
                points = [r["hip"], leg["knee"], leg["ankle"], leg["sole"]]
                if any(len(p) != 2 or not all(map(math.isfinite, p)) for p in points):
                    fail("关节坐标无效")
                for i in (0, 1):
                    d = math.dist(points[i], points[i+1])
                    if d <= 0 or abs(d / lengths.setdefault((key, i), d) - 1) > .01:
                        fail(key + " 腿长变化超过 1%")
                x, y = leg["sole"]
                if abs(x - r["travel"] - leg["ankle"][0]) > .01:
                    fail("脚底与踝横坐标脱离")
                if type(leg["down"]) is not bool or y > .01 or (leg["down"] and abs(y) > .01):
                    fail("穿地或支撑脚悬空")
                if leg["down"]:
                    if key not in pins:
                        if strikes and strikes[-1] == key:
                            fail("同侧重复落地")
                        strikes.append(key)
                        pins[key] = x
                    drift = max(drift, abs(pins[key] - x))
                    if drift > .5:
                        fail("支撑脚滑动超过 0.5 单位")
                else:
                    pins.pop(key, None)
            delta = r["L"]["ankle"][0] - r["R"]["ankle"][0]
            if abs(delta) > 1:
                sides.add(delta > 0)
            air |= not pins and max(r[k]["sole"][1] for k in ("L", "R")) < 0
            if r["run"] and len(pins) == 2:
                fail("跑步出现双支撑")
            if not r["run"] and not pins:
                fail("步行双脚离地")
            last = r
        if len(sides) < 2 or set(strikes) != {"L", "R"}:
            fail("未交替迈步，短镜头请补同速完整周期")
        if last["run"] and not air:
            fail("跑步未见腾空")
        result[name] = dict(contacts="".join(strikes), flight=air, drift=drift, frames=len(rows))
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("tracks", type=Path)
    args = parser.parse_args()
    print(json.dumps(check(json.loads(args.tracks.read_text(encoding="utf-8-sig"))), indent=2))
