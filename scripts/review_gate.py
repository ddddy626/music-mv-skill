"""Create a review packet, then validate evidence and route revisions. Python 3.10+."""
import argparse
from decimal import Decimal
import hashlib
import json
import math
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROUTES = ["01", "02", "03", "04", "05", "05B", "05C", "06", "06B", "06C", "07", "07B", "07C", "08", "08B", "09", "09B", "09C", "09D", "10", "10B", "10C", "10D", "10E", "10F", "11", "11B", "11C", "12"]
RUBRIC = {
    "角色美术": (15, "06/07"),
    "场景美术": (20, "08"),
    "色彩与光影": (15, "03"),
    "电影构图": (10, "09"),
    "故事情节": (15, "04/05"),
    "人物演绎": (15, "10"),
    "镜头衔接": (10, "09/11"),
}


def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def write(path, obj):
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2, allow_nan=False) + "\n",
                    encoding="utf-8")


def digest(path):
    with path.open("rb") as stream:
        h = hashlib.sha256()
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def number(x):
    return type(x) in (int, float) and math.isfinite(x)


def note(x):
    return isinstance(x, str) and bool(x.strip()) and x.strip().lower() not in {
        "todo", "待评", "待填写", "n/a", "无", "-", "ok", "通过"
    }


def check_inputs(cuts, cast, duration):
    if (not isinstance(cuts, list) or not cuts or cuts[0] != 0
            or not all(number(x) for x in cuts)
            or any(a >= b for a, b in zip(cuts, cuts[1:] + [duration]))):
        raise ValueError("cuts.json 必须从 0 递增且不含片尾终点")
    if not isinstance(cast, dict):
        raise ValueError("cast.json 应为角色 ID 到出场镜号数组的映射")
    for name, shots in cast.items():
        if (not name.strip() or not isinstance(shots, list) or not shots
                or not all(type(i) is int and 1 <= i <= len(cuts) for i in shots)
                or len(set(shots)) != len(shots)):
            raise ValueError(f"角色出场表无效 {name}")


def sample(video, cuts, cast, out):
    import cv2
    import numpy as np

    cap = cv2.VideoCapture(str(video))
    try:
        fps = cap.get(cv2.CAP_PROP_FPS)
        count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        if not cap.isOpened() or fps <= 0 or count <= 0:
            raise ValueError("视频无法解码")
        duration = count / fps
        check_inputs(cuts, cast, duration)
        frames = {}
        for i, (a, b) in enumerate(zip(cuts, cuts[1:] + [duration]), 1):
            images, positions = [], []
            lo, hi = math.ceil(a * fps), min(count, math.ceil(b * fps)) - 1
            if lo > hi:
                raise ValueError(f"镜头 {i} 没有可显示帧")
            for f in (.1, .5, .9):
                index = min(hi, max(lo, int((a + (b - a) * f) * fps)))
                cap.set(cv2.CAP_PROP_POS_FRAMES, index)
                ok, image = cap.read()
                if not ok:
                    raise ValueError(f"镜头 {i} 抽帧失败")
                h, w = image.shape[:2]
                width = min(w, 640 if w >= h else 360)
                images.append(cv2.resize(image, (width, max(1, round(h * width / w))),
                                         interpolation=cv2.INTER_AREA))
                positions.append(round(index / fps, 4))
            path = out / f"shot-{i:04}.png"
            ok, buf = cv2.imencode(".png", np.hstack(images))
            if not ok:
                raise ValueError("证据编码失败")
            path.write_bytes(buf.tobytes())
            frames[str(i)] = {"times": positions, "file": path.name, "sha256": digest(path)}
        return frames, duration
    finally:
        cap.release()


def template(manifest):
    return {
        "video_sha256": manifest["video_sha256"], "reviewer": "", "silent_story": "",
        "no_reuse": None, "sync_note": "", "reference_note": "",
        "shots": {key: {"pass": None, "observation": "", "visual_check": "", "fix": "", "route": ""}
                  for key in manifest["frames"]},
        "actors": {name: {"pass": None, "shots": shots, "continuity": "", "fix": ""}
                   for name, shots in manifest["cast"].items()},
        "scores": {key: {"points": None, "shots": [], "reason": "", "improvement": ""}
                   for key in RUBRIC},
        "pairs": {key: {"distinct": None, "reason": ""} for key in manifest["pairs"]}
    }


def attach_steps(out, manifest, source):
    from check_gait import check
    tracks = read(source)
    report = check(tracks)
    for name, data in (("steps.json", tracks), ("gait.json", report)):
        write(out / name, data)
        manifest["reports"][name] = digest(out / name)


def prepare(args):
    out = args.out
    if out.exists() and any(out.iterdir()):
        raise ValueError("请为每次审片使用独立空目录，避免覆盖旧评审")
    out.mkdir(parents=True, exist_ok=True)
    video = args.video.resolve()
    start_hash = digest(video)
    cuts, cast = read(args.cuts), read(args.cast)
    from check_staging import check as check_staging
    staging = read(args.staging)
    check_staging(staging, cast)
    write(out / "staging.json", staging)
    frames, duration = sample(video, cuts, cast, out)
    source = args.srt or args.lyric_source
    if source or args.lyrics_map or staging["theme"]["source"] == "lyrics":
        if not source or not args.lyrics_map:
            raise ValueError("歌词项目需提供 --lyrics-map 和 --srt 或 --lyric-source")
        from check_lyrics import check as check_lyrics
        mapping = read(args.lyrics_map)
        check_lyrics(mapping, source, cuts, duration)
        write(out / "lyrics-map.json", mapping)
        (out / "lyrics.srt").write_bytes(source.read_bytes())
    cmd = [sys.executable, str(HERE / "qa_check.py"), "--video", str(video),
           "--audio", str(args.audio), "--out-dir", str(out / "qa")]
    if args.ffmpeg:
        cmd.extend(["--ffmpeg", args.ffmpeg])
    if args.srt:
        cmd.extend(["--srt", str(args.srt), "--max-lyric-frames", "1000000"])
    subprocess.run(cmd, check=True)
    repeats = out / "repeats.json"
    result = subprocess.run([sys.executable, str(HERE / "check_repeats.py"),
                             str(video), str(args.cuts), "--crop", str(args.crop),
                             "--out", str(repeats)])
    if result.returncode not in (0, 2) or not repeats.is_file():
        raise ValueError("查重没有正常完成")
    pairs = ["-".join(map(str, item["shots"])) for item in read(repeats)["candidates"]]
    if digest(video) != start_hash:
        raise ValueError("生成证据期间视频已发生变化")
    manifest = {"video_sha256": start_hash, "cuts": cuts, "cast": cast, "frames": frames,
                "subtitles": bool(args.srt), "pairs": pairs,
                "reports": {p: digest(out / p) for p in ("qa/qa_summary.json", "repeats.json")}}
    if source:
        manifest["lyric_duration"] = duration
        for name in ("lyrics-map.json", "lyrics.srt"):
            manifest["reports"][name] = digest(out / name)
    manifest["staging"] = True
    manifest["reports"]["staging.json"] = digest(out / "staging.json")
    if getattr(args, "steps", None):
        attach_steps(out, manifest, args.steps)
    write(out / "manifest.json", manifest)
    write(out / "review.json", template(manifest))
    print(f"审片包已生成，{len(cuts)} 镜、{len(cast)} 角色。待填写 review.json")


def evaluate(m, r, qa, repeat):
    issues = []

    def require(ok, route, problem):
        if not ok:
            issues.append({"route": route, "problem": problem})

    require(m["video_sha256"] == r.get("video_sha256"), "12", "视频版本不匹配")
    for key in ("reviewer", "silent_story", "sync_note", "reference_note"):
        require(note(r.get(key)), "12", f"缺少审片记录 {key}")
    require(r.get("no_reuse") is True, "08/09", "未确认全片无镜头复用")
    if m.get("staging"):
        for key in m["frames"]:
            shot = r.get("shots", {}).get(key, {})
            require(note(shot.get("visual_check")), "10F", f"镜头 {key} 缺少可见性与方向复核")
    expected = template(m)
    for group in ("shots", "actors", "pairs", "scores"):
        require(set(r.get(group, {})) == set(expected[group]), "12", f"{group} 条目不完整或多余")
    for key in expected["shots"]:
        item = r.get("shots", {}).get(key, {})
        require(note(item.get("observation")), "12", f"镜头 {key} 缺少可见证据")
        if item.get("pass") is not True:
            route = item.get("route")
            if route not in ROUTES:
                route = "12"
            if item.get("pass") is None:
                require(False, "12", f"镜头 {key} 尚未审阅")
            else:
                require(False, route, f"镜头 {key} 失败，{item.get('fix') or '需填写整改动作'}")
    for name, ids in m["cast"].items():
        actor = r.get("actors", {}).get(name, {})
        require(actor.get("shots") == ids and actor.get("pass") is True
                and note(actor.get("continuity")), "10", f"{name} 动作未通过或未覆盖出场镜头，{actor.get('fix') or '检查表演连续性'}")
    for key in m["pairs"]:
        pair = r.get("pairs", {}).get(key, {})
        require(pair.get("distinct") is True and note(pair.get("reason")), "08/09",
                f"疑似重复镜头 {key} 未排除")
    total = Decimal(0)
    low = []
    for name, (weight, route) in RUBRIC.items():
        row = r.get("scores", {}).get(name, {})
        pts, refs = row.get("points"), row.get("shots")
        if not number(pts) or not 0 <= pts <= weight:
            require(False, "12", f"{name} 分数缺失或越界")
            continue
        total += Decimal(str(pts))
        require(isinstance(refs, list) and refs and all(type(i) is int and str(i) in m["frames"]
                for i in refs) and note(row.get("reason")) and note(row.get("improvement")),
                "12", f"{name} 需要有效镜号、观察理由与改进建议")
        if pts < weight * .75:
            low.append(name)
            require(False, route, f"{name} 低于 {weight * .75} 分")
    require(total >= 85, "03", "总分未达到 85")
    count = len(m["cuts"])
    require(repeat.get("shots") == count and repeat.get("pairs_checked") == count*(count-1)//2
            and ["-".join(map(str, p["shots"])) for p in repeat["candidates"]] == m["pairs"],
            "11", "查重覆盖与镜头表不符")
    motion, sharp, lyrics = (qa.get(k, {}) for k in ("motion", "sharpness", "lyrics"))
    require(qa.get("loudness", {}).get("passed") is True, "11", "响度未通过")
    require(motion.get("status") == "analyzed" and motion.get("static_segments") == [],
            "10/11", "静止段未排除或未检测")
    require(sharp.get("status") == "analyzed" and sharp.get("passed") is True,
            "11", "锐度未通过或未检测")
    if m["subtitles"]:
        require(lyrics.get("total_srt_lines", 0) > 0 and
                lyrics.get("total_srt_lines") == lyrics.get("extracted_count"),
                "01/11", "字幕抽帧不完整")
    return {"passed": not issues, "total": float(total), "below_minimum": low,
            "video_sha256": m["video_sha256"], "issues": issues}

def verify(out, video):
    m = read(out / "manifest.json")
    if digest(video) != m["video_sha256"]:
        raise ValueError("视频已更改，请重新生成审片包")
    if set(m["frames"]) != {str(i+1) for i in range(len(m["cuts"]))}:
        raise ValueError("镜头证据缺失")
    for key, item in m["frames"].items():
        name = f"shot-{int(key):04}.png"
        if name != item["file"] or digest(out / name) != item["sha256"]:
            raise ValueError(f"镜头 {key} 的证据已更改")
    for name in ("qa/qa_summary.json", "repeats.json"):
        if digest(out / name) != m["reports"][name]:
            raise ValueError(f"报告已更改 {name}")
    if m.get("staging") or "staging.json" in m["reports"]:
        from check_staging import check as check_staging
        if digest(out / "staging.json") != m["reports"]["staging.json"]:
            raise ValueError("调度证据已更改")
        check_staging(read(out / "staging.json"), m["cast"])
        if read(out / "staging.json")["theme"]["source"] == "lyrics" and "lyric_duration" not in m:
            raise ValueError("缺少歌词映射")
    if "lyric_duration" in m or "lyrics-map.json" in m["reports"]:
        from check_lyrics import check as check_lyrics
        for name in ("lyrics-map.json", "lyrics.srt"):
            if digest(out / name) != m["reports"][name]:
                raise ValueError("歌词证据已更改")
        check_lyrics(read(out / "lyrics-map.json"), out / "lyrics.srt", m["cuts"], m["lyric_duration"])
    if "steps.json" in m["reports"] or "gait.json" in m["reports"]:
        from check_gait import check
        for name in ("steps.json", "gait.json"):
            if digest(out / name) != m["reports"][name]:
                raise ValueError("步态证据已更改")
        if check(read(out / "steps.json")) != read(out / "gait.json"):
            raise ValueError("步态报告不一致")
    return evaluate(m, read(out / "review.json"), read(out / "qa/qa_summary.json"),
                    read(out / "repeats.json"))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="command", required=True)
    prep = sub.add_parser("prepare")
    prep.add_argument("--cuts", required=True, type=Path)
    prep.add_argument("--cast", required=True, type=Path)
    prep.add_argument("--audio", required=True, type=Path)
    source = prep.add_mutually_exclusive_group()
    source.add_argument("--srt", type=Path)
    source.add_argument("--lyric-source", type=Path)
    prep.add_argument("--lyrics-map", type=Path)
    prep.add_argument("--staging", required=True, type=Path)
    prep.add_argument("--steps", type=Path)
    prep.add_argument("--ffmpeg")
    prep.add_argument("--crop", type=float, default=.84)
    check = sub.add_parser("check")
    for parser in (prep, check):
        parser.add_argument("--video", type=Path, required=True)
        parser.add_argument("--out", type=Path, required=True)
    args = p.parse_args()
    if args.command == "prepare":
        prepare(args)
        return 0
    try:
        result = verify(args.out, args.video)
    except (OSError, KeyError, TypeError, ValueError, AttributeError, OverflowError) as exc:
        result = {"passed": False, "issues": [{"route": "12", "problem": str(exc)}]}
    if args.out.is_dir():
        write(args.out / "decision.json", result)
    print(json.dumps(result, ensure_ascii=False))
    return 0 if result["passed"] else 2


if __name__ == "__main__":
    sys.exit(main())
