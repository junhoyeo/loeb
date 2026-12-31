"""Summarize verdicts, counting worker failures separately from unsupported inputs."""
import collections
import json
import pathlib
import sys

def report(directory):
    counts = [collections.Counter() for _ in range(3)]
    for file in sorted(directory.glob("*.jsonl")):
        seen = set()
        for line in file.open():
            row = json.loads(line)
            key = row["op"], row["id"]
            if key in seen:
                raise ValueError(f"duplicate call in {file}: {key}")
            seen.add(key)
            op, label = row["op"], row["label"]
            group = label if label in ("equal", "different result", "different assignment",
                                       "worker failure", "worker timeout") else "unsupported"
            counts[op][group] += 1
            if label == "equal" and row["ns"] > 10 * row["lean_ns"] > 0:
                counts[op]["equal over 10x"] += 1
    return dict(zip(("isDefEq", "whnf", "synthInstance"), counts))

if __name__ == "__main__":
    print(json.dumps(report(pathlib.Path(sys.argv[1])), indent=2))
