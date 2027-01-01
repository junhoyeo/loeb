#!/usr/bin/env python3
"""Rank what keeps the declarations of a survey from matching, with follow-up errors under their root.

    library_causes.py DIR --mathlib DIR [--count N]        DIR holds one JSON record per module, at any depth

The survey already puts a command that names an earlier failed declaration under that failure. This
adds three kinds of links inside a file, always to an earlier failed command:
  variable  an unknown identifier, or an instance on one, that a failed `variable` command should
            have bound, or one that names a failed declaration;
  name      an unknown identifier or field that an unmatched declaration of the file should provide;
  instance  a missing instance of a class that the header of a failed instance declares (probable).
Names of the file are taken out of a cause, so that one cause has one row.

With --now DIR, a later run of the same files, each declaration is looked up by name: it matches now,
or something else stops it, or the same cause still does. The list is then ordered by the last number,
and a cause without such a declaration leaves it.
"""
import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path
import re
import subprocess

from compare import LEAN
from library_wave import cause, matched, owner
from render_report import table

UNKNOWN = re.compile(r"unknown identifier: (\S+)|unavailable field: (\S+)")
INSTANCE = re.compile(r"failed to synthesize instance(?: of type class\s+|: )([\w.]+)")
HEAD = re.compile(r"^\s*(?:@\[[^\]]*\]\s*|(?:noncomputable|protected|private|public|scoped|local|meta|unsafe)\s+)*"
                  r"(theorem|lemma|def|abbrev|structure|class|inductive|instance|variable)\b", re.M)
TOKEN = re.compile(r"[^\W\d][\w'.!?]*")
# A failed instance of the class on the right also leaves these classes without one.
WITHIN = {"Category": {"Quiver", "CategoryStruct"}, "PartialOrder": {"LE", "LT", "Preorder"},
          "Monoid": {"One", "Mul", "MulOne", "OfNat", "HMul", "HPow", "Semigroup"},
          "SemilatticeInf": {"Min"}, "Lattice": {"Min", "Max"}}


def command(lines, start):
    """Source of the command at a line: to the blank line after its declaration keyword."""
    text = []
    for row in lines[start-1:start+60]:
        if not row.strip() and HEAD.search("\n".join(text)):
            break
        text.append(row)
    return re.sub(r"/-.*?-/", "", "\n".join(text), flags=re.S)


def last(name):
    return name.rsplit(".", 1)[-1]


def is_variable(text):
    """A `variable` command of its own, not `variable ... in` before a declaration."""
    first = HEAD.search(text)
    return bool(first and first[1] == "variable" and len(HEAD.findall(text)) == 1)


def variables(lines, before):
    """The `variable` commands above a line, nearest first, as (line, source)."""
    for at in range(before-1, 0, -1):
        if lines[at-1].startswith("variable"):
            text = command(lines, at)
            if is_variable(text):
                yield at, text


def is_instance(event, lines, until):
    text = command(lines, event["line"])
    if re.search(r"\binstance\b", re.split(r":=|\bwhere\b", text)[0]):
        return True
    return any(re.search(r"attribute\s*\[[^\]]*\binstance\b[^\]]*\].*(?<![\w.])"+re.escape(event["name"])+r"(?![\w'.])", row)
               for row in lines[event["line"]:until-1])


def key(event, lines):
    """The cause of an event without the names of its file."""
    status = event["status"]
    found = re.search(r"unknown identifier: (\S+)", status)
    if found and last(found[1]) == last(event["name"]):
        return "error: unknown identifier: the recursive declaration itself"
    if re.search(r": attribute\s*$", status):
        used = re.findall(r"@\[(\w+)", command(lines, event["line"]))
        if len(used) == 1:
            return f"unsupported: attribute {used[0]}"
    status = re.sub(r"(unresolved macro-scoped identifier|declaration mismatch|different declaration set): .*", r"\1", status, flags=re.S)
    status = re.sub(r"command at byte \d+.*", "the parser stops here and the rest of the file is not read", status, flags=re.S)
    status = re.sub(r"kernel rejected \S+: ", "kernel rejected: ", status)
    status = re.sub(r"incomplete compiled result: (failed to synthesize instance).*", r"\1", status, flags=re.S)
    return " ".join(cause(status).split())


def link(event, events, lines, unmatched):
    """The earlier event that explains this one and the kind of link, or None."""
    before = [e for e in events if e["line"] < event["line"]]
    failed = {e["line"]: e for e in before}
    found = UNKNOWN.search(event["status"])
    if found:
        name = found[1] or found[2]
        for at, text in variables(lines, event["line"]) if found[1] else ():
            if name in TOKEN.findall(text):
                if at in failed:
                    return failed[at], "variable"
                used = {last(t) for t in TOKEN.findall(text) if len(last(t)) > 3}
                hit = next((e for e in before if e["line"] < at and last(e["name"]) in used), None)
                if hit:
                    return hit, "variable"
        return provider(last(name), event["line"], before, lines, unmatched, set())
    found = INSTANCE.search(event["status"])
    if not found:
        return None
    wanted = last(found[1])

    def gives(text):
        given = {last(t) for t in TOKEN.findall(text)}
        return wanted in given or any(wanted in WITHIN.get(g, ()) for g in given)
    for e in reversed(before):
        if is_instance(e, lines, event["line"]) and gives(
                re.split(r":=|\bwhere\b", command(lines, e["line"]))[0].rsplit(" : ", 1)[-1]):
            return e, "instance"
    used = set(TOKEN.findall(command(lines, event["line"])))
    for at, text in variables(lines, event["line"]):
        bound = {t for group in re.findall(r"[({]([^:(){}\[\]]+):", text) for t in group.split()}
        if at in failed and gives(text) and bound & used:
            return failed[at], "variable"
    return None


def provider(name, line, before, lines, unmatched, seen):
    """Follow an unmatched declaration of this file to the failed command behind it."""
    if len(name) < 4 or name in seen or name not in {last(n) for n in unmatched}:
        return None
    seen.add(name)
    for e in before:
        if last(e["name"]) == name:
            return e, "name"
    at = next((i for i, row in enumerate(lines[:line-1], 1) if re.search(
        r"\b(theorem|lemma|def|abbrev|structure|class|inductive|instance)\s+(\S*\.)?"+re.escape(name)+r"(?![\w'])", row)), None)
    if at is None:
        return None
    tokens = [last(t) for t in TOKEN.findall(command(lines, at))]
    for t in tokens:
        for e in before:
            if e["line"] < at and len(t) > 3 and last(e["name"]) == t:
                return e, "name"
    for t in tokens:
        if hit := provider(t, at, before, lines, unmatched, seen):
            return hit
    return None


def rerooted(record, lines):
    """Every event of a module with the event that it counts under, and the kinds of links on the way."""
    events = sorted(record.get("roots", {}).get("events", []), key=lambda e: e["line"])
    for e in events:
        root, kinds = e, []
        while hit := link(root, events, lines, record.get("unmatched", {})):
            root, kind = hit
            kinds.append(kind)
        yield e, root, kinds


def ranking(records, source):
    groups, totals = defaultdict(list), Counter()
    for r in records:
        missing = r["total"]-matched(r)
        if "roots" not in r:
            totals["file without a verdict"] += missing
            continue
        lines = source(r["module"]).read_text().splitlines()
        for e, root, kinds in rerooted(r, lines):
            if e["blocked"]:
                groups[owner(root["status"]), key(root, lines)].append((e["blocked"], r["module"], root, kinds, e.get("names")))
        traced = sum(e["blocked"] for e in r["roots"]["events"])
        totals["traced"] += traced
        totals["other body, accepted by Lean's kernel"] += r["counts"]["same type and the kernel accepts the value"]
        totals["no traced cause"] += missing-traced-r["counts"]["same type and the kernel accepts the value"]
    return sorted(groups.items(), key=lambda g: (-sum(x[0] for x in g[1]), g[0])), totals


def sources(mathlib):
    core = Path(subprocess.check_output([*LEAN, "--print-prefix"], text=True).strip())/"src/lean"
    return lambda m: (mathlib if m.startswith("Mathlib") else core).joinpath(*m.split(".")).with_suffix(".lean")


def later(groups, records, source):
    """Per cause: [match now, stopped by something else, still this cause, not measured again]."""
    new, causes = {r["module"]: r for r in records}, {}
    for r in records:
        if "roots" in r:
            lines = source(r["module"]).read_text().splitlines()
            for e, root, _ in rerooted(r, lines):
                for n in e["names"]:
                    causes[r["module"], n] = key(root, lines)
    out = {}
    for (who, why), rows in groups:
        state = out[who, why] = [0, 0, 0, 0]
        for blocked, mod, _, _, names in rows:
            if names is None:
                raise SystemExit(f"{mod}: the first run has no names; measure it again with this harness")
            r = new.get(mod)
            if r is None or "unmatched" not in r:
                state[3] += blocked
                continue
            for n in names:
                state[0 if n not in r["unmatched"] else 2 if causes.get((mod, n)) == why else 1] += 1
    return out


def report(groups, totals, count, now=None):
    gone = []
    if now:
        gone = [g for g in groups if not now[g[0]][2] and not now[g[0]][3]]
        groups = sorted((g for g in groups if g not in gone), key=lambda g: (-now[g[0]][2]-now[g[0]][3], g[0]))
    shown = groups[:count]
    rest = groups[count:]
    size = lambda rows: sum(x[0] for x in rows)
    out = [["Rank", "Blocked", "Of these by a link", "Cause", "Owner (first guess)", "Example", "Files (declarations)"]]
    if now:
        out[0][2:2] = ["Match now", "Stopped by something else now", "Still this cause", "Not measured again"]
    for i, ((who, why), rows) in enumerate(shown, 1):
        best, linked = Counter(), Counter()
        for blocked, mod, root, kinds, _ in rows:
            best[mod, root["line"], root["name"]] += blocked
            if kinds:
                linked["instance" if "instance" in kinds else kinds[-1]] += blocked
        (mod, line, name), _ = best.most_common(1)[0]
        files = Counter()
        for blocked, m, *_ in rows:
            files[m] += blocked
        out.append([i, size(rows), ", ".join(f"{k} {n}" for k, n in linked.most_common()) or "0", why, who,
                    f"`{mod}:{line}` "+("a `variable` command" if name == "(unnamed command)" else f"`{name}`"),
                    ", ".join(f"{m} ({k})" for m, k in files.most_common())])
        if now:
            out[-1][2:2] = now[who, why]
    tail = [["Part", "Declarations"], [f"The {len(shown)} causes above", sum(size(r) for _, r in shown)],
            [f"{len(rest)} smaller causes", sum(size(r) for _, r in rest)],
            *[[k, v] for k, v in totals.items() if k != "traced" and v], ["All that do not match", sum(totals.values())]]
    if now:
        tail[3:3] = [[f"{len(gone)} causes that left the list", sum(size(r) for _, r in gone)]]
        done = [["Cause that left the list", "Blocked before", "Match now", "Stopped by something else now"],
                *[[g[1], size(r), *now[g][:2]] for g, r in gone]]
        return table(out), table(tail), *([table(done)] if gone else [])
    return table(out), table(tail)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("directory", type=Path)
    ap.add_argument("--mathlib", required=True, type=Path)
    ap.add_argument("--count", type=int, default=25)
    ap.add_argument("--now", type=Path, help="records of a later run of the same files")
    args = ap.parse_args()
    def load(directory):
        return [json.loads(p.read_text()) for p in directory.rglob("[A-Z]*.json")]
    source = sources(args.mathlib)
    groups, totals = ranking(load(args.directory), source)
    now = later(groups, load(args.now), source) if args.now else None
    print("\n\n".join(report(groups, totals, args.count, now)))


if __name__ == "__main__":
    main()
