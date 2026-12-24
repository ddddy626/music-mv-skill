"""Validate per-performer blocking coverage. Does not replace film review."""
import json
import sys
from pathlib import Path


def check(plan, cast):
    expected = {(s, a) for a, shots in cast.items() for s in shots}
    seen = set()
    for row in plan:
        key = row["shot"], row["actor"]
        if key not in expected or key in seen:
            raise ValueError(f"unexpected or duplicate {key}")
        seen.add(key)
        if not all(isinstance(row[k], str) and row[k].strip() for k in ("trigger", "intent", "result")):
            raise ValueError(f"missing intent {key}")
        beats = row["beats"]
        frames = [b["frame"] for b in beats]
        if (len(beats) < 2 or any(type(f) is not int for f in frames + [row["start"], row["end"]])
                or frames != sorted(set(frames)) or not 0 <= row["start"] <= frames[0]
                or frames[-1] > row["end"]):
            raise ValueError(f"timing {key}")
        for b in beats:
            if not all(isinstance(b[k], str) and b[k].strip() for k in ("support", "target", "verb")):
                raise ValueError(f"missing action {key}")
        verbs = {b["verb"].strip().lower() for b in beats}
        if not row.get("hold", "").strip() and (len(verbs) < 2 or verbs <= {
                "走", "跑", "移动", "行走", "走路", "跑步", "走向", "walk", "run", "move"}):
            raise ValueError(f"movement only {key}")
    if seen != expected:
        raise ValueError(f"missing {expected - seen}")
    return len(seen)


if __name__ == "__main__":
    print(check(*(json.loads(Path(p).read_text(encoding="utf-8-sig")) for p in sys.argv[1:])))
