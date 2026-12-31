"""Prepare and summarize fixed-import grind calls from tactic_capture.lean."""
import argparse
import json
from collections import Counter
from pathlib import Path

MODULES = ("Init.Prelude", "Init.Core", "Mathlib.Basic.Logic.Basic",
           "Mathlib.Logic.Function.Basic", "Mathlib.Data.List.Basic", "Mathlib.Logic.Relation")


def lines(path):
    return [json.loads(line) for line in path.read_text().splitlines() if line.strip()]


def prepare(directory):
    events = lines(directory / "events.jsonl")
    imports = json.loads((directory / "imports.json").read_text())
    if any(i["module"] == directory.name for i in imports):
        raise ValueError(f"current module in import header: {directory.name}")
    (directory / "eligible").write_text("".join(f"{e['id']}\n" for e in events if not e["local_constants"]))
    (directory / "header").write_text("".join(
        f"{i['module']} {int(i['importAll'])} {int(i['isExported'])} {int(i['isMeta'])}\n" for i in imports))


def summarize(directory, results):
    events = lines(directory / "events.jsonl")
    path = directory / results
    measured = {r["id"]: r for r in lines(path)} if path.exists() else {}
    counts = Counter()
    for event in events:
        if event["local_constants"]:
            if event["id"] in measured:
                raise ValueError("unexpected measurement for same-file goal")
            status, details = "excluded", event["local_constants"]
        elif event["id"] not in measured:
            status, details = "unmeasured", "no result"
        else:
            row = measured.pop(event["id"])
            details = row["status"]
            status = ("solved" if details == "solved" else "timeout" if details == "unsupported: heartbeat limit"
                      else "rejected" if details.startswith("error:") else "unsupported")
            event.update(seconds=row["elapsed_ms"] / 1000, steps=row["steps"], setup_seconds=row["setup_ms"] / 1000)
        event.update(module=directory.name, status=status, detail=details)
        counts[status] += 1
        print(json.dumps(event, ensure_ascii=False))
    if measured:
        raise ValueError(f"results without captured events: {list(measured)}")
    return counts


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("action", choices=["prepare", "summarize"])
    ap.add_argument("directory", type=Path)
    ap.add_argument("--results", default="results.jsonl")
    args = ap.parse_args()
    for module in MODULES:
        folder = args.directory / module
        if args.action == "prepare":
            prepare(folder)
        else:
            summarize(folder, args.results)
