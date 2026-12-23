#!/usr/bin/env python3
"""
MV 成片自动质检脚本（音乐mv Skill 配套工具）

功能：
1. 测量导出视频与原曲的综合响度（LUFS），校验两者是否一致；
2. 每 0.5 秒抽帧并计算相邻帧像素均值差，定位“像幻灯片”的静止段落；
3. 读取 lyrics.srt，在每句歌词出现时刻抽帧，用于核对歌词音画同步；
4. 计算关键帧拉普拉斯锐度方差，自动拦截因低分画布小数缩放或过度压缩导致的发糊画面。
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any


def resolve_ffmpeg(custom_path: str | None) -> str:
    if custom_path:
        p = Path(custom_path)
        if p.exists():
            return str(p)
        raise RuntimeError(f"指定的 ffmpeg 不存在：{custom_path}")
    found = shutil.which("ffmpeg")
    if found:
        return found
    raise RuntimeError("未找到 ffmpeg，请将其加入系统 PATH 或通过 --ffmpeg 指定可执行文件路径。")


def measure_lufs(ffmpeg_bin: str, media_path: Path) -> dict[str, Any]:
    cmd = [
        ffmpeg_bin,
        "-hide_banner",
        "-i",
        str(media_path),
        "-af",
        "loudnorm=I=-16:TP=-1.5:LRA=11:print_format=json",
        "-f",
        "null",
        "-",
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    stderr = proc.stderr
    match = re.findall(r"\{[^{}]*\"input_i\"[^{}]*\}", stderr, flags=re.DOTALL)
    if not match:
        raise RuntimeError(f"无法从 ffmpeg 输出中解析响度信息（{media_path}）。")
    data = json.loads(match[-1])
    return {
        "file": str(media_path),
        "input_i_lufs": float(data["input_i"]),
        "input_tp_db": float(data["input_tp"]),
        "input_lra": float(data["input_lra"]),
    }


def parse_srt_timestamp(ts: str) -> float:
    h, m, rest = ts.strip().split(":")
    s, ms = rest.replace(".", ",").split(",")
    return int(h) * 3600 + int(m) * 60 + int(s) + int(ms) / 1000.0


def parse_srt(srt_path: Path) -> list[dict[str, Any]]:
    raw = srt_path.read_text(encoding="utf-8-sig", errors="replace")
    blocks = re.split(r"\r?\n\r?\n+", raw.strip())
    entries: list[dict[str, Any]] = []
    time_re = re.compile(r"(\d{2}:\d{2}:\d{2}[,\.]\d{3})\s*-->\s*(\d{2}:\d{2}:\d{2}[,\.]\d{3})")
    for block in blocks:
        lines = [line.strip() for line in block.splitlines() if line.strip()]
        if len(lines) < 2:
            continue
        t_match = None
        text_start = 0
        for idx, line in enumerate(lines):
            m = time_re.search(line)
            if m:
                t_match = m
                text_start = idx + 1
                break
        if not t_match:
            continue
        start_s = parse_srt_timestamp(t_match.group(1))
        end_s = parse_srt_timestamp(t_match.group(2))
        text = " ".join(lines[text_start:]).strip()
        if text:
            entries.append(
                {
                    "index": len(entries) + 1,
                    "start": round(start_s, 3),
                    "end": round(end_s, 3),
                    "text": text,
                }
            )
    return entries


def check_static_segments(
    ffmpeg_bin: str,
    video_path: Path,
    out_dir: Path,
    sample_fps: float = 2.0,
    diff_threshold: float = 1.8,
    min_static_sec: float = 1.5,
) -> dict[str, Any]:
    frames_dir = out_dir / "motion_frames"
    if frames_dir.exists():
        shutil.rmtree(frames_dir)
    frames_dir.mkdir(parents=True, exist_ok=True)

    cmd = [
        ffmpeg_bin,
        "-hide_banner",
        "-loglevel",
        "error",
        "-i",
        str(video_path),
        "-vf",
        f"fps={sample_fps},scale=320:-1",
        str(frames_dir / "frame_%05d.png"),
    ]
    subprocess.run(cmd, check=True)
    frame_files = sorted(frames_dir.glob("frame_*.png"))

    try:
        import numpy as np
        from PIL import Image
    except ImportError:
        return {
            "status": "extracted_only",
            "message": "已抽取每 0.5 秒检查帧，但缺少 pillow/numpy，无法自动计算帧差。可安装：pip install pillow numpy",
            "frame_count": len(frame_files),
            "frames_dir": str(frames_dir),
            "static_segments": [],
        }

    step_sec = 1.0 / sample_fps
    diffs: list[float] = []
    prev_arr = None
    for fpath in frame_files:
        with Image.open(fpath) as img:
            arr = np.asarray(img.convert("RGB"), dtype=np.float32)
        if prev_arr is not None:
            diffs.append(float(np.mean(np.abs(arr - prev_arr))))
        prev_arr = arr

    static_segments: list[dict[str, Any]] = []
    run_start = None
    for idx, d in enumerate(diffs):
        is_static = d < diff_threshold
        if is_static and run_start is None:
            run_start = idx
        elif not is_static and run_start is not None:
            dur = (idx - run_start) * step_sec
            if dur >= min_static_sec:
                static_segments.append(
                    {
                        "start_sec": round(run_start * step_sec, 2),
                        "end_sec": round(idx * step_sec, 2),
                        "duration_sec": round(dur, 2),
                        "mean_diff": round(sum(diffs[run_start:idx]) / max(1, idx - run_start), 3),
                    }
                )
            run_start = None
    if run_start is not None:
        dur = (len(diffs) - run_start) * step_sec
        if dur >= min_static_sec:
            static_segments.append(
                {
                    "start_sec": round(run_start * step_sec, 2),
                    "end_sec": round(len(diffs) * step_sec, 2),
                    "duration_sec": round(dur, 2),
                    "mean_diff": round(sum(diffs[run_start:]) / max(1, len(diffs) - run_start), 3),
                }
            )

    return {
        "status": "analyzed",
        "frame_count": len(frame_files),
        "sample_fps": sample_fps,
        "diff_threshold": diff_threshold,
        "static_segments": static_segments,
        "frames_dir": str(frames_dir),
    }


def extract_lyric_frames(
    ffmpeg_bin: str,
    video_path: Path,
    srt_path: Path,
    out_dir: Path,
    offset_sec: float = 0.25,
    max_frames: int = 60,
) -> dict[str, Any]:
    entries = parse_srt(srt_path)
    lyric_dir = out_dir / "lyric_frames"
    if lyric_dir.exists():
        shutil.rmtree(lyric_dir)
    lyric_dir.mkdir(parents=True, exist_ok=True)

    extracted: list[dict[str, Any]] = []
    for entry in entries[:max_frames]:
        ts = min(entry["end"], entry["start"] + offset_sec)
        out_png = lyric_dir / f"line_{entry['index']:03d}_{ts:06.2f}s.png"
        cmd = [
            ffmpeg_bin,
            "-hide_banner",
            "-loglevel",
            "error",
            "-ss",
            f"{ts:.3f}",
            "-i",
            str(video_path),
            "-vframes",
            "1",
            "-y",
            str(out_png),
        ]
        subprocess.run(cmd, check=True)
        extracted.append(
            {
                "index": entry["index"],
                "lyric_start": entry["start"],
                "sample_time": round(ts, 3),
                "text": entry["text"],
                "image": str(out_png),
            }
        )

    return {
        "total_srt_lines": len(entries),
        "extracted_count": len(extracted),
        "frames_dir": str(lyric_dir),
        "items": extracted,
    }


def check_sharpness(
    ffmpeg_bin: str,
    video_path: Path,
    out_dir: Path,
    sample_images: list[Path] | None = None,
    blur_threshold: float = 45.0,
) -> dict[str, Any]:
    """计算全分辨率关键帧拉普拉斯梯度方差（防分数倍缩放或过度压缩导致模糊）。"""
    try:
        import numpy as np
        from PIL import Image
    except ImportError:
        return {
            "status": "skipped",
            "message": "缺少 pillow/numpy，跳过锐度检测。可安装：pip install pillow numpy",
        }

    targets = [p for p in (sample_images or []) if p.exists()]
    if not targets:
        sharp_dir = out_dir / "sharpness_frames"
        if sharp_dir.exists():
            shutil.rmtree(sharp_dir)
        sharp_dir.mkdir(parents=True, exist_ok=True)
        cmd = [
            ffmpeg_bin,
            "-hide_banner",
            "-loglevel",
            "error",
            "-i",
            str(video_path),
            "-vf",
            "fps=0.2",
            str(sharp_dir / "sharp_%04d.png"),
        ]
        subprocess.run(cmd, check=True)
        targets = sorted(sharp_dir.glob("sharp_*.png"))[:20]

    scores: list[dict[str, Any]] = []
    for img_path in targets:
        with Image.open(img_path) as im:
            gray = np.asarray(im.convert("L"), dtype=np.float32)
        # 4-neighbor Laplacian kernel via numpy slicing (fast, no OpenCV dependency)
        lap = (
            -4.0 * gray[1:-1, 1:-1]
            + gray[:-2, 1:-1]
            + gray[2:, 1:-1]
            + gray[1:-1, :-2]
            + gray[1:-1, 2:]
        )
        var = float(np.var(lap))
        scores.append({"file": img_path.name, "laplacian_var": round(var, 2)})

    if not scores:
        return {"status": "empty", "message": "未找到可供检测锐度的帧。"}

    vals = [s["laplacian_var"] for s in scores]
    mean_var = round(sum(vals) / len(vals), 2)
    min_item = min(scores, key=lambda x: x["laplacian_var"])
    blurry = [s for s in scores if s["laplacian_var"] < blur_threshold]

    return {
        "status": "analyzed",
        "checked_frames": len(scores),
        "blur_threshold": blur_threshold,
        "mean_laplacian_var": mean_var,
        "min_frame": min_item,
        "blurry_frames": blurry,
        "passed": len(blurry) == 0,
    }


def build_report_md(report: dict[str, Any]) -> str:
    lines = ["# MV 成片自动质检报告", ""]
    loud = report.get("loudness")
    if loud:
        lines.extend(
            [
                "## 1. 音频响度一致检查（LUFS）",
                "",
                f"- 成片响度：`{loud['video']['input_i_lufs']:.2f} LUFS`",
                f"- 原曲响度：`{loud['audio']['input_i_lufs']:.2f} LUFS`",
                f"- 响度差值：`{loud['diff_lufs']:.2f} LUFS`（{'通过 ✅' if loud['passed'] else '偏差过大，建议统一响度 ⚠️'}）",
                "",
            ]
        )

    motion = report.get("motion")
    if motion:
        lines.extend(["## 2. 静止段检查（防幻灯片）", ""])
        if motion["status"] != "analyzed":
            lines.append(f"- {motion.get('message', '仅完成抽帧')}")
        elif not motion["static_segments"]:
            lines.append("- 未检测到明显静止段落，画面动态良好 ✅")
        else:
            lines.append(f"- 共检测到 **{len(motion['static_segments'])}** 处疑似静止段，建议补充角色/镜头缓动：")
            for seg in motion["static_segments"]:
                lines.append(
                    f"  - `{seg['start_sec']:.2f}s - {seg['end_sec']:.2f}s`（持续 {seg['duration_sec']:.2f}s，帧差均值 {seg['mean_diff']}）"
                )
        lines.append("")

    lyrics = report.get("lyrics")
    if lyrics:
        lines.extend(
            [
                "## 3. 歌词时间轴抽帧核验",
                "",
                f"- 共解析字幕 `{lyrics['total_srt_lines']}` 句，已抽取核验帧 `{lyrics['extracted_count']}` 张。",
                f"- 核验图片目录：`{lyrics['frames_dir']}`",
                "",
            ]
        )

    sharp = report.get("sharpness")
    if sharp:
        lines.extend(["## 4. 画面锐度检查（防模糊）", ""])
        if sharp.get("status") != "analyzed":
            lines.append(f"- {sharp.get('message', '跳过')}")
        else:
            lines.append(
                f"- 检测帧数：`{sharp['checked_frames']}`｜平均拉普拉斯锐度：`{sharp['mean_laplacian_var']}`"
                f"｜最低帧：`{sharp['min_frame']['file']}`（`{sharp['min_frame']['laplacian_var']}`）"
            )
            if sharp["passed"]:
                lines.append("- 全片锐度良好，未检测到明显模糊帧 ✅")
            else:
                lines.append(
                    f"- 检出 **{len(sharp['blurry_frames'])}** 帧低于锐度阈值（`<{sharp['blur_threshold']}`），"
                    "请排查低分画布小数缩放或视频编码过度压缩 ⚠️："
                )
                for b in sharp["blurry_frames"][:10]:
                    lines.append(f"  - `{b['file']}`（锐度 `{b['laplacian_var']}`）")
        lines.append("")

    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description="MV 成片响度、静止段、歌词同步与锐度防模糊质检工具")
    parser.add_argument("--video", type=Path, required=True, help="导出的 MV 视频路径，如 mv.mp4")
    parser.add_argument("--audio", type=Path, default=None, help="原曲音频路径，如 song.mp3（用于对比 LUFS）")
    parser.add_argument("--srt", type=Path, default=None, help="歌词字幕路径，如 lyrics.srt（用于抽帧核验对齐）")
    parser.add_argument("--out-dir", type=Path, default=Path("qa_report"), help="质检报告输出目录")
    parser.add_argument("--ffmpeg", type=str, default=None, help="可选：手动指定 ffmpeg 可执行文件路径")
    parser.add_argument("--diff-threshold", type=float, default=1.8, help="判定静止帧的像素差阈值（默认 1.8）")
    parser.add_argument("--min-static-sec", type=float, default=1.5, help="判定静止段的最短持续秒数（默认 1.5）")
    parser.add_argument("--blur-threshold", type=float, default=45.0, help="判定发糊帧的拉普拉斯锐度阈值（默认 45.0）")
    parser.add_argument("--max-lyric-frames", type=int, default=60, help="最多抽取多少句歌词的核验帧（默认 60）")
    args = parser.parse_args()

    try:
        ffmpeg_bin = resolve_ffmpeg(args.ffmpeg)
    except RuntimeError as exc:
        print(f"[错误] {exc}", file=sys.stderr)
        return 1

    video_path = args.video.resolve()
    if not video_path.exists():
        print(f"[错误] 找不到视频文件：{video_path}", file=sys.stderr)
        return 1

    out_dir = args.out_dir.resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    report: dict[str, Any] = {"video": str(video_path)}

    if args.audio:
        audio_path = args.audio.resolve()
        if not audio_path.exists():
            print(f"[错误] 找不到原曲文件：{audio_path}", file=sys.stderr)
            return 1
        vid_l = measure_lufs(ffmpeg_bin, video_path)
        aud_l = measure_lufs(ffmpeg_bin, audio_path)
        diff = abs(vid_l["input_i_lufs"] - aud_l["input_i_lufs"])
        report["loudness"] = {
            "video": vid_l,
            "audio": aud_l,
            "diff_lufs": round(diff, 3),
            "passed": diff <= 0.5,
        }

    report["motion"] = check_static_segments(
        ffmpeg_bin=ffmpeg_bin,
        video_path=video_path,
        out_dir=out_dir,
        sample_fps=2.0,
        diff_threshold=args.diff_threshold,
        min_static_sec=args.min_static_sec,
    )

    lyric_sample_paths: list[Path] = []
    if args.srt:
        srt_path = args.srt.resolve()
        if not srt_path.exists():
            print(f"[错误] 找不到字幕文件：{srt_path}", file=sys.stderr)
            return 1
        report["lyrics"] = extract_lyric_frames(
            ffmpeg_bin=ffmpeg_bin,
            video_path=video_path,
            srt_path=srt_path,
            out_dir=out_dir,
            max_frames=args.max_lyric_frames,
        )
        lyric_sample_paths = [Path(item["image"]) for item in report["lyrics"]["items"]]

    report["sharpness"] = check_sharpness(
        ffmpeg_bin=ffmpeg_bin,
        video_path=video_path,
        out_dir=out_dir,
        sample_images=lyric_sample_paths,
        blur_threshold=args.blur_threshold,
    )

    md = build_report_md(report)
    (out_dir / "qa_summary.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    (out_dir / "qa_summary.md").write_text(md, encoding="utf-8")
    print(md)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
