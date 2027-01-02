#!/usr/bin/env python3
"""Compare frontend JSONL with declarations produced from the same source by Lean."""
import argparse
from type_audit import classify_types
from functools import lru_cache
from collections import Counter
import json
import hashlib
import math
import os
import re
from pathlib import Path
import subprocess
import tempfile

HERE = Path(__file__).resolve().parent
LEAN = ["elan", "run", "leanprover/lean4:v4.35.0", "lean"]
# The leanOptions of Mathlib's lakefile that change terms; DumpEnv.lean sets the same ones.
MATHLIB_OPTIONS = ["-DautoImplicit=false", "-DmaxSynthPendingDepth=3"]
DUMP = [*LEAN, "--run", str(HERE / "DumpEnv.lean")]
EXACT = "same term"
RENAMED = "same term, other binder names"
NONDEP = "same term, other let nondep flags"
RENAMED_NONDEP = "same term, other binder names and let nondep flags"
SAME_TERMS = (EXACT, RENAMED, NONDEP, RENAMED_NONDEP)
CHECKED = "same type and the kernel accepts the value"
CLASSES = [*SAME_TERMS, CHECKED, "different type", "unsupported", "error", "not reached"]


def lines(data):
    for line in data.splitlines():
        if line.strip():
            row = json.loads(line)
            if not isinstance(row, dict):
                raise ValueError("expected a JSON object")
            yield row


def split_stream(rows, file):
    # Early command-driver builds predate the import header.
    header = None
    if rows and "file" in rows[0]:
        header, rows = rows[0], rows[1:]
        ms = header.get("import_ms")
        if Path(header["file"]).resolve() != file.resolve():
            raise ValueError("import header names a different source file")
        if type(ms) not in (int, float) or not math.isfinite(ms) or ms < 0:
            raise ValueError("invalid import_ms")
    if any(not isinstance(c.get("name"), str) or not isinstance(c.get("status"), str) for c in rows):
        raise ValueError("command rows require string name and status")
    for cmd in rows:
        entries = cmd.get("missing_generated", [])
        if not isinstance(entries, list):
            raise ValueError("missing_generated must be an array")
        for entry in entries:
            if (not isinstance(entry, dict) or
                    not all(isinstance(entry.get(k), str) and entry[k] for k in ("declaration", "attribute")) or
                    "name" not in entry or not (entry["name"] is None or isinstance(entry["name"], str) and entry["name"]) or
                    not isinstance(entry.get("status"), str) or not entry["status"].startswith("unsupported:") or
                    not entry["status"].partition(":")[2].strip() or entry["name"] == entry["declaration"]):
                raise ValueError("invalid missing_generated entry")
    return header, rows


def evidence_id(commands):
    # Ignore timing noise; any change in the commands or terms invalidates the
    # pre-timing verification of a fully equivalent run.
    h = hashlib.sha256()
    for cmd in commands:
        record = {k: v for k, v in cmd.items() if k not in {"parse_ms", "elab_ms", "kernel_ms"}}
        h.update((json_key(record) + "\n").encode())
    return h.hexdigest()


class Killed(RuntimeError):
    """Something outside ended the process; this says nothing about the file."""


def lean(args):
    p = subprocess.run([*DUMP, *map(str, args)], text=True, capture_output=True)
    if p.returncode in (-9, 137):
        raise Killed("Lean oracle")
    if p.returncode:
        raise ValueError("Lean oracle failed: " + (p.stderr + p.stdout)[-2400:])
    return list(lines(p.stdout))


def json_key(x):
    return json.dumps(x, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False)


# Node ids are local to a single declaration. Put both DAGs in a common interner
# before comparing roots; this also handles different topological order and sharing.
SLOTS = {"succ": (1,), "max": (1, 2), "imax": (1, 2), "sort": (1,), "app": (1, 2),
         "lam": (3, 4), "pi": (3, 4), "let": (2, 3, 4), "proj": (3,)}
ARITY = {"zero": 1, "param": 2, "succ": 2, "max": 3, "imax": 3, "sort": 2, "bvar": 2,
         "const": 3, "app": 3, "lam": 5, "pi": 5, "let": 6, "proj": 4, "str": 2, "nat": 2}


def roots(record, intern, *, ignore_binder_names=False, ignore_nondep=False):
    ids = []

    def ref(i):
        if type(i) is not int or not 0 <= i < len(ids):
            raise ValueError("invalid DAG reference")
        return ids[i]

    for node in record["nodes"]:
        row = list(node)
        k = row[0]
        if len(row) != ARITY[k]:
            raise ValueError("invalid node arity")
        if k in ("lam", "pi", "let"):
            if not isinstance(row[1], list) or not all(isinstance(x, str) or
                    (type(x) is int and x >= 0) for x in row[1]):
                raise ValueError("invalid binder name")
            if ignore_binder_names:
                row[1] = []
        if k == "let":
            if type(row[5]) is not bool:
                raise ValueError("invalid let nondep flag")
            if ignore_nondep:
                row[5] = False
        for i in SLOTS.get(k, ()):
            row[i] = ref(row[i])
        if k == "const":
            row[2] = [ref(i) for i in row[2]]
        key = json_key(row)
        ids.append(intern.setdefault(key, len(intern)))
    info = list(record["meta"])
    if info[0] == "rec":
        info[-1] = [[ctor, fields, ref(rhs)] for ctor, fields, rhs in info[-1]]
    val = record["value"]
    return (json_key(record["params"]), ref(record["type"]), json_key(info),
            None if val is None else ref(val))


def root_pair(reference, candidate, **options):
    intern = {}
    return roots(reference, intern, **options), roots(candidate, intern, **options)


def by_position(ref, got):
    """Löb's record with the universe parameters renamed to Lean's by their position."""
    if len(ref["params"]) != len(got["params"]):
        return got
    names = {json.dumps(g): r for g, r in zip(got["params"], ref["params"])}
    nodes = [["param", names.get(json.dumps(n[1]), n[1])] if n[0] == "param" else n for n in got["nodes"]]
    return dict(got, nodes=nodes, params=ref["params"])


def verdict(ref, got):
    """How the type and universe parameters of a declaration differ from Lean's."""
    a, b = root_pair(ref, got, ignore_binder_names=True, ignore_nondep=True)
    if a[1] != b[1]:
        a, b = root_pair(ref, by_position(ref, got), ignore_binder_names=True, ignore_nondep=True)
        return "another type" if a[1] != b[1] else "names of universe parameters"
    if a[0] == b[0]:
        return "equal"
    return "order of universe parameters" if sorted(map(str, ref["params"])) == sorted(map(str, got["params"])) else "other universe parameters"


def compare(reference, commands, verify):
    out, extra, pending = {}, [], {}
    indexed = {}
    by_id = {}
    missing_generated = []
    for r in reference:
        if r["name"] in indexed:
            raise ValueError("ambiguous reference name: " + r["name"])
        indexed[r["name"]] = r
        by_id[json_key(r["id"])] = r["name"]
    for cmd in commands:
        name, status = cmd["name"], cmd["status"]
        missing = cmd.get("missing_generated", [])
        missing_generated.extend(missing)
        missing_names = {entry["name"] for entry in missing}
        records = cmd.get("declarations", [])
        if not isinstance(records, list):
            raise ValueError("declarations must be an array")
        if "names" in cmd:
            names = cmd["names"]
            if not isinstance(names, list) or any(not isinstance(n, str) for n in names):
                raise ValueError("names must be an array of constant names")
            present = {r["name"] for r in records}
            records = [*records, *({"name": n} for n in names if n not in present and n not in missing_names)]
            if any(n not in names for n in present) or len(set(names)) != len(names):
                extra.append({"name": name, "status": "inconsistent declaration list"})
        if not records and not (missing and "names" in cmd and status == "ok"):
            if name in indexed and name not in missing_names:
                records = [{"name": name}]
            elif status not in ("ok", "success", "accepted") or (name and not {"names", "declarations"}.intersection(cmd)):
                extra.append({"name": name, "status": status, "reason": cmd.get("reason", "")})
        for rec in records:
            n = by_id.get(json_key(rec.get("id")), rec["name"])
            if n not in indexed:
                extra.append({"name": n, "status": "unexpected declaration"})
                continue
            if n in out:
                out[n] = ("error", "duplicate declaration")
                pending.pop(n, None)
                continue
            if status == "unsupported" or status.startswith("unsupported:"):
                out[n] = ("unsupported", cmd.get("reason") or cmd.get("what") or status.partition(":")[2].strip() or "unspecified")
            elif status not in ("ok", "success", "accepted"):
                out[n] = ("error", cmd.get("reason") or status)
            else:
                try:
                    r = indexed[n]
                    if (json_key(r["id"]) != json_key(rec["id"]) or rec["name"] not in
                            (r["name"], ".".join(map(str, r["id"])))):
                        raise ValueError("name components differ")
                    a, b = root_pair(r, rec)
                    if a == b:
                        out[n] = (EXACT, "")
                        continue
                    a, b = root_pair(r, rec, ignore_binder_names=True, ignore_nondep=True)
                    if a[:2] != b[:2]:
                        out[n] = ("different type", "")
                    elif a[2] != b[2]:
                        out[n] = ("error", "declaration metadata differs")
                    elif a[3] == b[3]:
                        named_a, named_b = root_pair(r, rec, ignore_nondep=True)
                        if named_a == named_b:
                            out[n] = (NONDEP, "")
                        else:
                            flagged_a, flagged_b = root_pair(r, rec, ignore_binder_names=True)
                            out[n] = (RENAMED if flagged_a == flagged_b else RENAMED_NONDEP, "")
                    elif a[3] is None or b[3] is None:
                        out[n] = ("error", "missing or unexpected value")
                    else:
                        out[n] = ("error", "awaiting independent kernel check")
                        pending[n] = rec
                except (KeyError, ValueError, TypeError, IndexError) as exc:
                    out[n] = ("error", "missing or malformed declaration evidence: " + str(exc))
    # A missing sibling has no roots to compare. Attribute only its exact
    # oracle name, after all command rows, so contradictory evidence cannot win
    # merely by appearing earlier or later in the stream.
    generated_results = {}
    for entry in missing_generated:
        n = entry["name"]
        if n not in indexed:
            continue
        if n in out:
            generated_results[n] = ("error", "declaration reported both emitted and missing")
            pending.pop(n, None)
        else:
            generated_results.setdefault(n, ("unsupported", entry["status"].partition(":")[2].strip()))
    out.update(generated_results)
    if pending:
        lookup = {json_key(r['id']): n for n, r in pending.items()}
        for result in verify(list(pending.values())):
            key = json_key(result["id"])
            if key not in lookup:
                raise ValueError("unexpected kernel verdict")
            n = lookup.pop(key)
            out[n] = (CHECKED, "") if result["accepted"] is True else ("error", result["reason"])
    rows = [dict(name=n, result=c, reason=why) for n in indexed
            for c, why in [out.get(n, ("not reached", ""))]]
    return rows, extra, missing_generated


def declaration_causes(rows):
    """Count one observed blocker per named oracle declaration, in frequency order."""
    causes = Counter()
    for row in rows:
        result = row["result"]
        if result in (*SAME_TERMS, CHECKED, "not reached"):
            continue
        reason = row["reason"]
        if result == "error":
            # Command messages include byte offsets; kernel failures include the
            # affected constant name. Neither identifies a distinct failure mode.
            reason = re.sub(r"^error: (?:[0-9]+: )?", "", reason)
            reason = re.sub(r"^kernel rejected .*: (Error\.[^:]+)$", r"kernel rejected: \1", reason)
        causes[(result, reason)] += 1
    return [dict(result=status, reason=reason, declarations=n)
            for (status, reason), n in sorted(causes.items(), key=lambda item: (-item[1], item[0]))]


def module_name(file, mathlib):
    for ancestor in file.parents:
        if (ancestor == mathlib or (ancestor.name == "lean" and ancestor.parent.name == "src")
                or ancestor == Path.cwd()):
            return ".".join(file.relative_to(ancestor).with_suffix("").parts)
    return file.stem


@lru_cache(maxsize=1)
def lean_lib():
    return subprocess.check_output([*LEAN, "--print-libdir"], text=True).strip()


def frontend(exe, file, mathlib=None):
    mod = module_name(file, mathlib)
    root = file.parents[mod.count(".")]
    return [exe, str(file), "--search", str(root), "--search", lean_lib()] + (
        ["--mathlib", str(mathlib)] if mathlib else [])


def audit_types(file, mod, wrong, cmds, reference):
    if not wrong:
        return []
    records, positions, failed = {}, {}, {}
    id_names = {json_key(v["id"]):v["name"] for v in reference}
    for cmd in cmds:
        at = cmd.get("start",0)
        if cmd["status"] != "ok":
            for name in [cmd["name"], *cmd.get("names",[])]:
                failed.setdefault(name,at)
        else:
            for rec in cmd.get("declarations",[]):
                n = id_names.get(json_key(rec.get("id")))
                if n in wrong:
                    records[n],positions[n] = rec,at
        for entry in cmd.get("missing_generated",[]):
            if entry["name"] is not None:
                failed.setdefault(entry["name"],at)
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp)/"types.jsonl"
        path.write_text("".join(json_key(rec)+"\n" for rec in records.values()))
        checks = lean(["--types", file, mod, path])
    kernel = {id_names[json_key(k["id"])]:k for k in checks}
    if set(kernel)!=wrong or len(kernel)!=len(checks):
        raise ValueError("incomplete kernel type comparison")
    lean_records = {r["name"]: r for r in reference}
    return [dict(row, difference=verdict(lean_records[row["name"]], records[row["name"]]))
            for row in classify_types(records,kernel,positions,failed)]


def report(file, exe, mathlib=None, evidence=None, trust_olean=False, *, reference=None, command_log=None):
    file = file.resolve()
    mod = module_name(file, mathlib)
    if reference is None:
        reference = lean([file, mod])
    command = frontend(exe, file, mathlib) if evidence is None else []
    if trust_olean:
        command.append("--trust-olean")
    issue = None
    cmds = []
    data = ""
    if evidence is None:
        try:
            p = subprocess.run(command, text=True, capture_output=True)
        except FileNotFoundError:
            issue = "executable not found: " + exe
        else:
            if p.returncode:
                issue = f"exit {p.returncode}: {p.stderr[-1000:].strip()}"
            data = p.stdout
    else:
        data = evidence.read_text()
    for line in data.splitlines():
        try:
            cmds.extend(lines(line))
        except ValueError as exc:
            issue = f"malformed frontend stream: {exc}"
            break

    try:
        header, cmds = split_stream(cmds, file)
    except ValueError as exc:
        issue, header, cmds = str(exc), None, []

    def verify(candidates):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "candidates.jsonl"
            path.write_text("".join(json_key(c) + "\n" for c in candidates))
            return lean(["--check", file, mod, path])

    if command_log is not None:
        command_log.extend(cmds)
    rows, extra, missing_generated = compare(reference, cmds, verify)
    wrong = {x["name"] for x in rows if x["result"]=="different type"}
    type_audit = audit_types(file, mod, wrong, cmds, reference)
    counts = Counter(r["result"] for r in rows)
    # On a failed command the driver's recovery appendage consists only of a
    # name. Count these as diagnostic restorations, never as source emissions.
    restored = {d["name"] for c in cmds if trust_olean and c["status"] != "ok"
                for d in c.get("declarations", []) if set(d) == {"name"}}
    blockers = Counter(c["status"].partition(":")[2].strip() or c.get("reason") or c.get("what") or "unspecified"
                       for c in cmds if c["status"] == "unsupported" or c["status"].startswith("unsupported:"))
    return {"command_evidence_id": evidence_id(cmds), "verified": [r for r in rows if r["result"] in (*SAME_TERMS, CHECKED)][:20],
            "module": mod, "file": str(file), "import_ms": header["import_ms"] if header else None, "total": len(rows),
            "counts": {k: counts[k] for k in CLASSES},
            "type_audit": type_audit,
            "restored_names": sorted(restored),
            "missing_generated": missing_generated,
            "declaration_causes": declaration_causes(rows),
            "unsupported_commands": blockers.most_common(20),
            "unsupported": Counter(r["reason"] for r in rows if r["result"] == "unsupported").most_common(20),
            "first_differences": [r for r in rows if r["result"] not in SAME_TERMS][:10],
            "driver_error": issue, "unmatched_commands": extra, "declarations": rows,
            "all_same": bool(rows) and not issue and not extra and not missing_generated and sum(counts[k] for k in SAME_TERMS) == len(rows)}


def absolute(s):
    path = Path(s)
    if not path.is_absolute():
        raise argparse.ArgumentTypeError("expected an absolute path")
    return path.resolve()


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("file", type=Path)
    ap.add_argument("--mathlib", type=absolute)
    ap.add_argument("--loeb-elab", default=os.environ.get("LOEB_ELAB", "loeb-elab"))
    ap.add_argument("--evidence", type=Path, help="replay captured frontend JSONL")
    mode = ap.add_mutually_exclusive_group()
    mode.add_argument("--trust-olean", action="store_true", help="show only the recovery run")
    mode.add_argument("--strict", action="store_true", help="show only the strict run")
    ap.add_argument("--details", action="store_true")
    args = ap.parse_args()
    ref = lean([args.file.resolve(), module_name(args.file.resolve(), args.mathlib)])
    paired = not (args.strict or args.trust_olean or args.evidence)
    modes = (False, True) if paired else (args.trust_olean,)
    data = {}
    for trust in modes:
        r = report(args.file, args.loeb_elab, args.mathlib, args.evidence, trust, reference=ref)
        if not args.details:
            del r["declarations"]
        data["recovery" if trust else "strict"] = r
    print(json.dumps(data if paired else r, indent=2, ensure_ascii=False))
    return 0 if data.get("strict", r)["all_same"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
