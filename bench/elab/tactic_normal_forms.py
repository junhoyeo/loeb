"""Compare simp goal telescopes from tactic_trace_cli with Lean's evalSimp InfoTree.

Inputs: JSONL from tactic_normal_forms.lean and stderr from tactic_trace_cli.
Pair repeated visits by source span AND structural input, not just line number.
"""
import argparse
import collections
import json
from pathlib import Path

REFS = {"succ": (1,), "imax": (1, 2), "max": (1, 2), "app": (1, 2),
        "sort": (1,), "proj": (3,), "pi": (3, 4), "lam": (3, 4), "let": (2, 3, 4)}


def key(goals, pool, universes):
    result = []
    for goal in goals:
        if "unchecked" in goal:
            raise ValueError(goal["unchecked"])
        ids = []
        for raw in goal["nodes"]:
            row = list(raw)
            if row[0] == "param":
                label = json.dumps(row[1], ensure_ascii=False)
                row[1] = universes.setdefault(label, len(universes))
            if row[0] in ("pi", "lam", "let"):
                row[1] = None
            for i in REFS.get(row[0], ()):
                row[i] = ids[row[i]]
            if row[0] == "const":
                if row[1][-1:] == ["_tacticReplayMVar"]:
                    name = ("hole", tuple(row[1]))
                    row[1] = ["_tacticReplayMVar", universes.setdefault(name, len(universes))]
                row[2] = [ids[i] for i in row[2]]
            term = json.dumps(row, separators=(",", ":"), ensure_ascii=False)
            ids.append(pool.setdefault(term, len(pool)))
        result.append((tuple((ids[t], ids[v] if v is not None else None) for t, v in goal["locals"]), ids[goal["target"]]))
    return tuple(result)


def compare(reference, log):
    by_span = collections.defaultdict(list)
    for i, line in enumerate(reference.read_text().splitlines()):
        row = json.loads(line)
        by_span[row["start"], row["end"]].append((i, row))
    used = set()
    counts = collections.Counter()
    reasons = collections.Counter()
    observations = []
    lines = log.read_text().splitlines()
    if not any(line.startswith("END ") for line in lines):
        raise ValueError(f"incomplete run: {log}")
    for line in lines:
        if not line.startswith("SIMP "):
            continue
        row = json.loads(line[5:])
        span = row["start"], row["end"]
        counts["reached"] += 1
        if row["status"] != "ok":
            reasons[row["status"]] += 1
            status = "no result"
        else:
            pool = {}
            status = "unmatched input"
            try:
                refs = [(i, r) for i, r in by_span[span] if i not in used]
                ours = {}
                before = key(row["before"], pool, ours)
                after = key(row["after"], pool, ours)
                comparisons = []
                for i, ref in refs:
                    names = {}
                    same_input = before == key(ref["before"], pool, names)
                    same_output = after == key(ref["after"], pool, names)
                    comparisons.append((i, same_input, same_output))
                matched = [pair for pair in comparisons if pair[1]]
                if matched:
                    i, _, same = matched[0]
                    status = "equal" if same else "different"
                    used.add(i)
                elif len(comparisons) == 1:
                    i, _, same = comparisons[0]
                    status = "equal output only" if same else "different output and input"
                    used.add(i)
                elif not refs:
                    status = "no Lean event"
            except ValueError as exc:
                status = "unchecked"
                reasons[str(exc)] += 1
        counts[status] += 1
        observations.append({"start": span[0], "end": span[1], "result": status, **({"reason": row["status"]} if row["status"] != "ok" else {})})
    return {"lean": sum(map(len, by_span.values())), "counts": counts, "reasons": reasons, "observations": observations}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("reference", type=Path)
    parser.add_argument("log", type=Path)
    args = parser.parse_args()
    print(json.dumps(compare(args.reference, args.log), ensure_ascii=False, indent=2))
