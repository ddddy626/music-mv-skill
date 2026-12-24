"""Local transcription draft. FFmpeg decodes the original to a mono signal."""
import argparse
from pathlib import Path
import shutil
import subprocess


def stamp(ms):
    minutes, rest = divmod(ms, 60000)
    hours, minutes = divmod(minutes, 60)
    return f"{hours:02}:{minutes:02}:{rest//1000:02},{rest%1000:03}"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("audio", type=Path)
    parser.add_argument("--out", type=Path, default=Path("lyrics.srt"))
    parser.add_argument("--model", default="small", help="Model name or local directory")
    parser.add_argument("--language", default=None)
    parser.add_argument("--ffmpeg")
    args = parser.parse_args()
    if not args.audio.is_file():
        parser.error("Missing audio")
    if args.out.exists():
        parser.error("Refusing to overwrite existing subtitles. Use a new --out path")
    import numpy as np
    from faster_whisper import WhisperModel
    ff = args.ffmpeg or shutil.which("ffmpeg")
    if not ff:
        from imageio_ffmpeg import get_ffmpeg_exe
        ff = get_ffmpeg_exe()
    data = subprocess.check_output([ff, "-v", "error", "-i", str(args.audio),
                                    "-ac", "1", "-ar", "16000", "-f", "f32le", "-"])
    signal = np.frombuffer(data, dtype="<f4")
    model = WhisperModel(args.model, device="cpu", compute_type="int8")
    segments, _ = model.transcribe(signal, language=args.language, word_timestamps=True,
                                   condition_on_previous_text=False)
    blocks = []
    last = 0
    for seg in segments:
        start = max(last, round(seg.start * 1000))
        end = min(len(signal) // 16, round(seg.end * 1000))
        text = " ".join(seg.text.split())
        if end > start and text:
            blocks.append(f"{len(blocks)+1}\n{stamp(start)} --> {stamp(end)}\n{text}\n\n")
            last = end
    if not blocks:
        raise RuntimeError("No timed speech detected")
    with args.out.open("x", encoding="utf-8-sig") as stream:
        stream.writelines(blocks)
    print(f"{len(blocks)} cues. Check singing, silence and repetitions against the audio.")


if __name__ == "__main__":
    main()
