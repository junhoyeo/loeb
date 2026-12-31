"""Publish the frozen library replay and a ranked runtime handoff from its census."""
import argparse
from collections import Counter, defaultdict
import json
import subprocess
from pathlib import Path

from tactic_library import dump


def summarize(manifest, rows, root):
    calls = manifest["calls"]
    ids = [(r["module"],r["id"],r["tactic"]) for r in calls]
    if len(ids) != 600 or len(set(ids)) != 600 or ids != [(r["module"],r["id"],r["tactic"]) for r in rows]:
        raise ValueError("expected a complete replay of exactly the 600 frozen events")
    frequencies = manifest["frequencies"]
    kinds = defaultdict(Counter)
    for r in rows: kinds[r["tactic"]][r["result"]] += 1
    if set(kinds) != set(frequencies):
        raise ValueError("sample must include every observed tactic kind")
    runtime = Counter()
    census = [(p.parent.name, r) for p in sorted(root.glob("*/census.json"))
              for r in json.loads(p.read_text())]
    # A builtin can be registered even if the file does not import its declaration.
    # In that case getModuleIdxFor? returns none, not the current source module.
    owners = {r["handler"]:r["owner"] for m,r in census if r["owner"] != m}
    missing = sorted({r["handler"] for _,r in census} - owners.keys())
    names = root/"builtin-names"
    names.write_text("\n".join(missing)+"\n")
    if missing:
        data = subprocess.check_output(["nice","elan","run","leanprover/lean4:v4.35.0","lean","--run",
            str(Path(__file__).with_name("tactic_library_owners.lean")),str(names)],text=True)
        owners.update(dict(map(json.loads,data.splitlines())))
    for m,r in census:
        owner = owners.get(r["handler"],m)
        external = owner.split(".",1)[0] not in ("Lean","Std","Init")
        deferred_core = r["tactic"] in ("Lean.Parser.Tactic.decide","Lean.Parser.Tactic.omega",
                                        "Lean.Parser.Tactic.grind","Lean.Parser.Tactic.nativeDecide")
        if external or deferred_core:
            runtime[r["handler"],owner,r["tactic"],r["kind"]]+=1
    handlers = [dict(handler=h, owner=m, tactic=t, kind=k, calls=n)
                for (h,m,t,k),n in sorted(runtime.items(),key=lambda p:(-p[1],p[0]))]
    combined = [{**c,"owner":owners.get(c["handler"],c["module"]),"result":r["result"],"reason":r["reason"]} for c,r in zip(calls,rows)]
    return dict(seed=manifest["seed"],eligible=manifest["eligible"],files=manifest["files"],
                failures=manifest["failures"],frequencies=frequencies,counts=dict(kinds),
                runtime=handlers,calls=combined)


def markdown(report):
    sums = sum(report["counts"].values(),Counter())
    lines = ["# Library tactic replay", "",
      f"Lean 4.35.0 recorded {report['eligible']:,} eligible handler invocations across "
      f"{report['files']-len(report['failures'])} of the {report['files']} frozen [library modules](library.md). "
      f"The 600-call sample covers all {len(report['counts'])} observed syntax kinds. "
      f"{sums['equal']} matched, {sums['unsupported']} returned Unsupported, {sums['different']} differed, "
      f"and {sums['unavailable']} could not be compared.", "",
      "Each syntax kind receives one sample place. Remaining places are allocated in proportion to "
      "call frequency by the highest-averages method. Within each kind, SHA-256 ranks "
      f"`{report['seed']}:module:event-id`. Generated calls and macro expansions are eligible, including "
      "children of other sampled calls. Structural sequence containers are excluded. This is a "
      "coverage benchmark, not a uniform estimate of all Mathlib proofs.", "",
      "The native runner receives only entry states; expected outputs are compared afterward. "
      "Equal includes matching rejections independently reproduced in Lean without recovery. "
      "Different includes both unexpected errors and returned goals that differ. Unavailable is "
      "reserved for capture, restore, or comparison failures. Nothing is resampled.", "",
      "| Tactic syntax | All calls | Sample | Equal | Unsupported | Different | Unavailable |",
      "|---|---:|---:|---:|---:|---:|---:|"]
    for k,n in sorted(report["frequencies"].items(),key=lambda x:(-x[1],x[0])):
        cs = report["counts"][k]
        name = k.removeprefix("Lean.Parser.Tactic.").replace("|","\\|")
        lines.append(f"| `{name}` | {n} | {sum(cs.values())} | {cs['equal']} | {cs['unsupported']} | "
                     f"{cs['different']} | {cs['unavailable']} |")
    lines.extend(["", "The [machine-readable results](tactic_library_results.json) contain every "
                  "selected event and its verdict, full-census handler counts for the runtime, and "
                  "the exact failure reason for each discrepancy.", "",
                  "Run `python3 bench/elab/tactic_library.py MATHLIB_ROOT OUTPUT_DIR` with the "
                  "built Mathlib dependencies on `LEAN_PATH`. Use `--manifest bench/elab/tactic_library_results.json` "
                  "to replay this frozen draw directly."])
    return "\n".join(lines)+"\n"


if __name__ == "__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("directory",type=Path)
    p.add_argument("output_directory",type=Path)
    a=p.parse_args()
    r=summarize(json.loads((a.directory/"manifest.json").read_text()),
                json.loads((a.directory/"results.json").read_text()),a.directory)
    dump(a.output_directory/"tactic_library_results.json",r)
    (a.output_directory/"tactic_library.md").write_text(markdown(r))
