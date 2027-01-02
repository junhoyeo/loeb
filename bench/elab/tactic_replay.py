"""Compare independently replayed tactics by event id. Missing inputs and Lean/Blood
rejection disagreements are never credited as equal outputs."""
import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path

from tactic_normal_forms import key

MODULES = ("Basic.Logic.Basic", "Logic.Function.Basic", "Data.List.Basic", "Logic.Relation")
TACTICS = ("simp", "rcases", "refine", "cases", "rw", "exact", "constructor", "induction", "split")


def read_lines(path):
    return [json.loads(line) for line in path.read_text().splitlines()]


def state_key(goals, pool, levels):
    return key(goals, pool, levels), [(g["flags"], g["tag"]) for g in goals]


def compare(ref, result):
    if result.get("phase") == "restore":
        return "unavailable", result["status"]
    pool, aa, bb = {}, {}, {}
    try:
        if state_key(ref["before"], pool, aa) != state_key(result["before"], pool, bb):
            return "unavailable", "restored input differs"
        if ref.get("rejected"):
            expected = {"other": (), "rewrite-no-match": ("rewrite pattern not found", "rewrite found no occurrence"),
                        "simp-unchanged": ("simp made no progress",),
                        "reflexivity": ("sides are not definitionally equal", "relation endpoints differ",
                                        "reflexivity needs a binary relation", "no reflexivity theorem"),
                        "reflexivity-not-binary": ("reflexivity needs a binary relation",),
                        "reflexivity-no-lemma": ("no reflexivity theorem",),
                        "assumption": ("assumption failed",),
                        "apply-no-unifier": ("application conclusion does not unify with target",),
                        "type-mismatch": ("type mismatch",),
                        "guard-target": ("guard_target mismatch",),
                        "unsolved-goals": ("unsolved goals",),
                        "motive": ("ill-typed rewrite motive",),
                        "instance": (), "omega": ("omega could not prove the goal",)}[ref["rejected"]]
            status = result["status"]
            if status.startswith("error:") and (any(status.endswith(s) for s in expected) or
                    ref["rejected"] == "instance" and "failed to synthesize instance" in status):
                return "equal", "same rejection: " + ref["rejected"]
            if status.startswith("unsupported:"):
                return "unsupported", status
            return "different", "Lean rejected: " + ref["rejected"] + "; Blood: " + status
        if result["status"] != "ok":
            return ("unsupported" if result["status"].startswith("unsupported:") else "different"), result["status"]
        if state_key(ref["after"], pool, aa) == state_key(result["after"], pool, bb):
            return "equal", ""
        return "different", "remaining goals differ"
    except ValueError as err:
        return "unavailable", str(err)


def report(root):
    rows = []
    by_handler = defaultdict(Counter)
    for mod in MODULES:
        folder = root / mod.replace(".", "_")
        refs = read_lines(folder / "oracle.jsonl")
        answers = read_lines(folder / "blood.jsonl")
        if [r["id"] for r in refs] != list(range(len(refs))) or [r["id"] for r in answers] != list(range(len(refs))):
            raise ValueError(f"incomplete run: {mod}")
        for ref, actual in zip(refs, answers):
            label, reason = compare(ref, actual["result"])
            rows.append(dict(module=mod, id=ref["id"], tactic=ref["tactic"], start=ref["start"],
                             end=ref["end"], result=label, reason=reason))
        for owner, (name, (kind, n)) in json.loads((folder / "runtime.json").read_text()):
            by_handler[owner, name, kind][mod] += n
    runtime = [dict(owner=m, name=n, kind=k, count=sum(cs.values()), modules=dict(cs))
               for (m,n,k),cs in by_handler.items()]
    runtime.sort(key=lambda entry: (-entry["count"], entry["kind"], entry["name"]))
    counts = {k: dict(Counter(r["result"] for r in rows if r["tactic"] == k)) for k in TACTICS}
    return {"counts": counts, "observations": rows}, runtime


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("--plan", action="store_true")
    parser.add_argument("--results", type=Path)
    parser.add_argument("--runtime", type=Path)
    opts = parser.parse_args()
    if opts.plan:
        for r in read_lines(opts.directory / "oracle.jsonl"):
            print(r["id"], r["env"], r["db"])
    else:
        data, handlers = report(opts.directory)
        for path, value in [(opts.results,data),(opts.runtime,handlers)]:
            if path: path.write_text(json.dumps(value, indent=2, ensure_ascii=False) + "\n")
        print("| Tactic | Calls | Equal | Unsupported | Different | Unavailable |")
        print("|---|---:|---:|---:|---:|---:|")
        for k, cs in data["counts"].items():
            print("|", k, "|", sum(cs.values()), "|", " | ".join(str(cs.get(x,0)) for x in
                  ("equal","unsupported","different","unavailable")), "|")
