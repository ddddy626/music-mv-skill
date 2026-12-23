#!/usr/bin/env python3
"""
音频节奏与歌词分析脚本（音乐mv Skill 配套工具）

功能：
1. 使用 librosa 测量 BPM、节拍点、能量起伏段落、明显停顿点及最后一个重音时间点；
2. 可选调用 openai-whisper 将歌词转写为 lyrics.srt（目录中已有 lyrics.srt 时自动复用），
   并标记低置信度片段供人工核对错别字；
3. 输出 JSON 与 Markdown 摘要，便于写入 song.md。
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any


def format_timestamp_srt(seconds: float) -> str:
    ms_total = max(0, int(round(seconds * 1000)))
    hours = ms_total // 3_600_000
    minutes = (ms_total % 3_600_000) // 60_000
    secs = (ms_total % 60_000) // 1000
    ms = ms_total % 1000
    return f"{hours:02d}:{minutes:02d}:{secs:02d},{ms:03d}"


def format_mmss(seconds: float) -> str:
    seconds = max(0.0, seconds)
    mins = int(seconds // 60)
    secs = seconds % 60
    return f"{mins:02d}:{secs:05.2f}"


def analyze_rhythm(audio_path: Path) -> dict[str, Any]:
    try:
        import librosa
        import numpy as np
    except ImportError as exc:
        raise RuntimeError(
            "缺少音频分析依赖，请先安装：pip install librosa numpy"
        ) from exc

    y, sr = librosa.load(str(audio_path), sr=None, mono=True)
    duration = float(librosa.get_duration(y=y, sr=sr))

    tempo_raw, beat_frames = librosa.beat.beat_track(y=y, sr=sr)
    tempo = float(np.asarray(tempo_raw).squeeze())
    beat_times = [round(float(t), 3) for t in librosa.frames_to_time(beat_frames, sr=sr)]

    # 能量曲线（用于识别停顿区间与段落强度参考）
    hop_length = 512
    rms = librosa.feature.rms(y=y, hop_length=hop_length)[0]
    times = librosa.frames_to_time(np.arange(len(rms)), sr=sr, hop_length=hop_length)
    rms_norm = rms / (float(np.max(rms)) + 1e-8)

    # 检测停顿/低音全撤区间（持续 >= 0.6 秒且相对能量 < 0.12）
    pause_mask = rms_norm < 0.12
    pauses: list[dict[str, Any]] = []
    start_idx = None
    for idx, is_quiet in enumerate(pause_mask):
        if is_quiet and start_idx is None:
            start_idx = idx
        elif not is_quiet and start_idx is not None:
            t_start = float(times[start_idx])
            t_end = float(times[idx - 1])
            if t_end - t_start >= 0.6 and t_start > 1.0 and t_end < duration - 1.0:
                pauses.append(
                    {
                        "start": round(t_start, 2),
                        "end": round(t_end, 2),
                        "duration": round(t_end - t_start, 2),
                    }
                )
            start_idx = None

    # 粗粒度能量段落划分（按 4 秒窗口聚合，辅助判断前奏/主歌/副歌/尾奏）
    window_sec = 4.0
    energy_profile: list[dict[str, Any]] = []
    cur = 0.0
    while cur < duration:
        nxt = min(duration, cur + window_sec)
        mask = (times >= cur) & (times < nxt)
        mean_e = float(np.mean(rms_norm[mask])) if np.any(mask) else 0.0
        if mean_e < 0.25:
            level = "低（前奏/间奏/停顿/尾声参考）"
        elif mean_e < 0.55:
            level = "中（主歌/铺垫参考）"
        else:
            level = "高（副歌/情绪高潮参考）"
        energy_profile.append(
            {
                "start": round(cur, 2),
                "end": round(nxt, 2),
                "energy": round(mean_e, 3),
                "hint": level,
            }
        )
        cur = nxt

    # 检测最后一个明显重音（onset strength 峰值）
    onset_env = librosa.onset.onset_strength(y=y, sr=sr, hop_length=hop_length)
    onset_peaks = librosa.onset.onset_detect(
        onset_envelope=onset_env, sr=sr, hop_length=hop_length, backtrack=False
    )
    last_accent_sec = round(duration, 2)
    if len(onset_peaks) > 0:
        peak_strengths = onset_env[onset_peaks]
        threshold = float(np.percentile(peak_strengths, 55))
        strong_peaks = [p for p, s in zip(onset_peaks, peak_strengths) if s >= threshold]
        chosen = strong_peaks[-1] if strong_peaks else onset_peaks[-1]
        last_accent_sec = round(float(librosa.frames_to_time(chosen, sr=sr, hop_length=hop_length)), 2)

    return {
        "file": str(audio_path),
        "duration_sec": round(duration, 2),
        "duration_mmss": format_mmss(duration),
        "bpm": round(tempo, 1),
        "beat_count": len(beat_times),
        "beat_times": beat_times,
        "pauses": pauses,
        "last_accent_sec": last_accent_sec,
        "last_accent_mmss": format_mmss(last_accent_sec),
        "energy_profile": energy_profile,
    }


def transcribe_lyrics(
    audio_path: Path,
    srt_path: Path,
    model_name: str = "medium",
    language: str | None = None,
) -> dict[str, Any]:
    if srt_path.exists() and srt_path.stat().st_size > 0:
        return {
            "status": "reused_existing",
            "srt_path": str(srt_path),
            "low_confidence_segments": [],
        }

    try:
        import whisper
    except ImportError as exc:
        raise RuntimeError(
            "未安装 openai-whisper。请安装：pip install openai-whisper，"
            "或改用剪辑软件导出 lyrics.srt 放入目录后重试。"
        ) from exc

    model = whisper.load_model(model_name)
    kwargs: dict[str, Any] = {}
    if language:
        kwargs["language"] = language
    result = model.transcribe(str(audio_path), **kwargs)

    segments = result.get("segments", [])
    srt_lines: list[str] = []
    low_conf: list[dict[str, Any]] = []

    for idx, seg in enumerate(segments, start=1):
        start_s = float(seg.get("start", 0.0))
        end_s = float(seg.get("end", 0.0))
        text = str(seg.get("text", "")).strip()
        if not text:
            continue
        srt_lines.append(
            f"{idx}\n{format_timestamp_srt(start_s)} --> {format_timestamp_srt(end_s)}\n{text}\n"
        )
        avg_logprob = float(seg.get("avg_logprob", 0.0))
        no_speech_prob = float(seg.get("no_speech_prob", 0.0))
        if avg_logprob < -0.6 or no_speech_prob > 0.5:
            low_conf.append(
                {
                    "index": idx,
                    "start": round(start_s, 2),
                    "end": round(end_s, 2),
                    "text": text,
                    "avg_logprob": round(avg_logprob, 3),
                    "no_speech_prob": round(no_speech_prob, 3),
                }
            )

    srt_path.write_text("\n".join(srt_lines), encoding="utf-8")
    return {
        "status": "transcribed",
        "srt_path": str(srt_path),
        "segment_count": len(srt_lines),
        "low_confidence_segments": low_conf,
    }


def render_markdown(rhythm: dict[str, Any], lyric_info: dict[str, Any] | None) -> str:
    lines = [
        "# 音频节奏与结构分析摘要",
        "",
        f"- **音频文件**：`{rhythm['file']}`",
        f"- **总时长**：{rhythm['duration_sec']} 秒（`{rhythm['duration_mmss']}`）",
        f"- **预估 BPM**：{rhythm['bpm']}",
        f"- **检测到节拍数**：{rhythm['beat_count']}",
        f"- **最后一个明显重音点**：{rhythm['last_accent_sec']} 秒（`{rhythm['last_accent_mmss']}`）",
        "",
        "## 明显停顿 / 留白区间",
    ]
    if rhythm["pauses"]:
        for p in rhythm["pauses"]:
            lines.append(
                f"- `{format_mmss(p['start'])} - {format_mmss(p['end'])}`（{p['start']}s - {p['end']}s，持续 {p['duration']}s）"
            )
    else:
        lines.append("- 未检测到超过 0.6 秒的明显全撤停顿区间。")

    lines.extend(["", "## 能量起伏参考（每 4 秒窗口）", ""])
    lines.append("| 时间段 | 相对能量 (0-1) | 段落参考 |")
    lines.append("| :--- | :---: | :--- |")
    for seg in rhythm["energy_profile"]:
        lines.append(
            f"| `{format_mmss(seg['start'])} - {format_mmss(seg['end'])}` | {seg['energy']:.3f} | {seg['hint']} |"
        )

    lines.extend(
        [
            "",
            "## 节拍点列表（前 40 个示例，完整列表见 JSON）",
            "",
            ", ".join(f"{t:.2f}s" for t in rhythm["beat_times"][:40]),
        ]
    )

    if lyric_info:
        lines.extend(["", "## 歌词转写状态", ""])
        lines.append(f"- 状态：`{lyric_info['status']}`")
        lines.append(f"- 字幕文件：`{lyric_info['srt_path']}`")
        low_conf = lyric_info.get("low_confidence_segments", [])
        if low_conf:
            lines.extend(["", "### 低置信度/建议人工核对的歌词", ""])
            for item in low_conf:
                lines.append(
                    f"- #{item['index']} `{format_mmss(item['start'])} - {format_mmss(item['end'])}`："
                    f"{item['text']}（logprob={item['avg_logprob']}, no_speech={item['no_speech_prob']}）"
                )
        else:
            lines.append("- 未检出低置信度片段（伴奏较重时仍建议人工听一遍核对错别字）。")

    lines.append("")
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description="分析 MP3 歌曲的 BPM、节拍、段落能量，并可选转写 lyrics.srt")
    parser.add_argument("audio", type=Path, help="输入音频/视频文件路径，如 song.mp3")
    parser.add_argument("--out-json", type=Path, default=None, help="输出完整 JSON 路径")
    parser.add_argument("--out-md", type=Path, default=None, help="输出 Markdown 摘要路径")
    parser.add_argument("--transcribe", action="store_true", help="使用 Whisper 转写 lyrics.srt（已有则复用）")
    parser.add_argument("--srt-path", type=Path, default=None, help="lyrics.srt 保存/读取路径（默认与音频同目录）")
    parser.add_argument("--whisper-model", default="medium", help="Whisper 模型大小（默认 medium）")
    parser.add_argument("--language", default=None, help="可选语言代码，如 zh / en / ja")
    args = parser.parse_args()

    audio_path = args.audio.resolve()
    if not audio_path.exists():
        print(f"[错误] 找不到文件：{audio_path}", file=sys.stderr)
        return 1

    try:
        rhythm = analyze_rhythm(audio_path)
    except RuntimeError as exc:
        print(f"[错误] {exc}", file=sys.stderr)
        return 2

    lyric_info = None
    if args.transcribe:
        srt_path = args.srt_path or (audio_path.parent / "lyrics.srt")
        try:
            lyric_info = transcribe_lyrics(
                audio_path=audio_path,
                srt_path=srt_path,
                model_name=args.whisper_model,
                language=args.language,
            )
        except RuntimeError as exc:
            print(f"[警告] 歌词转写跳过：{exc}", file=sys.stderr)

    payload = {"rhythm": rhythm, "lyrics": lyric_info}
    md_text = render_markdown(rhythm, lyric_info)

    if args.out_json:
        args.out_json.parent.mkdir(parents=True, exist_ok=True)
        args.out_json.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")

    if args.out_md:
        args.out_md.parent.mkdir(parents=True, exist_ok=True)
        args.out_md.write_text(md_text, encoding="utf-8")

    print(md_text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
