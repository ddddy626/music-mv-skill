"""Check distinct shots, excluding subtitle pixels. Exit 2 on review candidates."""
import argparse
import json
from pathlib import Path

import cv2
import numpy as np


def check(path, cuts, crop=0.84):
    if not cuts or cuts[0] != 0 or any(a >= b for a, b in zip(cuts, cuts[1:])):
        raise ValueError("Expected ascending shot starts in seconds beginning at 0")
    cap = cv2.VideoCapture(str(path))
    fps = cap.get(cv2.CAP_PROP_FPS)
    n = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    if fps <= 0 or n <= 0 or cuts[-1] >= n / fps or not 0 < crop <= 1:
        raise ValueError("Invalid video, final cut or crop")
    samples = []
    for a, b in zip(cuts, cuts[1:] + [n / fps]):
        frames = []
        for k in (.2, .5, .8):
            cap.set(cv2.CAP_PROP_POS_FRAMES, int((a + k * (b - a)) * fps))
            ok, frame = cap.read()
            if not ok:
                raise RuntimeError(f"Unreadable frame in shot at {a}s")
            roi = frame[:int(len(frame) * crop)]
            thumb = cv2.resize(roi, (64, 32), interpolation=cv2.INTER_AREA)
            frames.append(cv2.cvtColor(thumb, cv2.COLOR_BGR2GRAY))
        samples.append(np.array(frames, dtype=np.float32))
    cap.release()
    pairs = []
    for i, x in enumerate(samples):
        for j in range(i):
            y = samples[j]
            mad = np.abs(x - y).mean(axis=(1, 2))
            def norm(v):
                return (v - v.mean()) / max(float(v.std()), 1e-5)
            similarity = float((norm(x) * norm(y)).mean())
            if (mad < 6).sum() >= 2 or similarity > .94:
                pairs.append(dict(shots=[j + 1, i + 1], seconds=[cuts[j], cuts[i]],
                                  mad=mad.round(2).tolist(), correlation=round(similarity, 4)))
    return dict(shots=len(cuts), pairs_checked=len(cuts)*(len(cuts)-1)//2, candidates=pairs)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("video", type=Path)
    p.add_argument("cuts", type=Path, help="JSON array of shot start times in seconds")
    p.add_argument("--crop", type=float, default=.84)
    p.add_argument("--out", type=Path, default=Path("repeats.json"))
    args = p.parse_args()
    result = check(args.video, json.loads(args.cuts.read_text(encoding="utf-8-sig")), args.crop)
    args.out.write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(result)
    raise SystemExit(2 if result["candidates"] else 0)
