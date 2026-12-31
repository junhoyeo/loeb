#!/usr/bin/env python3
"""Run every test on both engines. A test that needs the host counts only if it passes natively.

The VM refuses a test that reads files, starts processes or uses the clock. Such a test is
accepted only in the folders of HOST; everywhere else a refusal fails the run.
"""
import argparse
from collections import Counter
import json
import subprocess

HOST = ("elab/", "runtime/", "replay/", "bench/replay/")
REASON = "host effects require native execution"


def run(blood, engine, timeout):
    p = subprocess.run([blood, "test", "--engine", engine, "--timeout", str(timeout), "--json"],
                       text=True, stdout=subprocess.PIPE)
    try:
        return dict(json.loads(p.stdout), process_exit=p.returncode)
    except ValueError:
        raise SystemExit(f"{engine}: no report, exit {p.returncode}: {p.stdout[-2000:]}")


def tests(report):
    out = {(c["path"], c["name"]): c.get("refusal") or "" for c in report["choices"]}
    if len(out) != len(report["choices"]) or len(out) != report["picked"]:
        raise SystemExit(f"{report['requested_engine']}: the list of tests is not complete")
    return out


def judge(vm, native):
    """Return the problems, and the native-only tests per folder."""
    problems = []
    a, b = tests(vm), tests(native)
    if not b:
        problems.append("no test ran")
    for name, r, refused in (("vm", vm, sum(map(bool, a.values()))), ("native", native, 0)):
        for key, want in (("failed", 0), ("skipped", 0), ("omitted", 0), ("refused", refused),
                          ("passed", r["picked"]-refused), ("executed", r["picked"]-refused)):
            if r[key] != want:
                problems.append(f"{name}: {key} is {r[key]}, expected {want}")
        # Blood's own verdict: ok and 0, or not ok and 2 when its only complaint is a refusal.
        verdict = r.get("ok"), r.get("exit_code"), r.get("process_exit")
        if verdict != ((False, 2, 2) if refused else (True, 0, 0)):
            problems.append(f"{name}: Blood ends with ok, exit_code, exit = {verdict} and {refused} refused tests")
    problems += [f"native refuses {p}: {n}: {why}" for (p, n), why in b.items() if why]
    problems += [f"on one engine only: {p}: {n}" for p, n in sorted(a.keys() ^ b.keys())]
    host = Counter()
    for (path, name), why in a.items():
        if why == REASON and path.startswith(HOST):
            host[next(f for f in HOST if path.startswith(f)).rstrip("/")] += 1
        elif why:
            problems.append(f"the VM must run {path}: {name}: {why}")
    return problems, host


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--blood", default="blood")
    ap.add_argument("--timeout", type=int, default=300, help="seconds per test")
    args = ap.parse_args()
    native = run(args.blood, "native", args.timeout)
    vm = run(args.blood, "vm", args.timeout)
    problems, host = judge(vm, native)
    for p in problems:
        print(p)
    print(f"{native['picked']} tests: {vm['executed']} on both engines, {sum(host.values())} native only "
          f"({', '.join(f'{k} {v}' for k, v in sorted(host.items())) or 'none'}); {len(problems)} problems")
    return int(bool(problems))


if __name__ == "__main__":
    raise SystemExit(main())
