#!/usr/bin/env python3
"""Compare definitions with `do` blocks from Init, Std and Lean with the terms of Lean 4.35.0.

    do_sample.py draw --out DIR            write the sample: 100 files with 3 definitions each
    do_sample.py run --out DIR --loeb-elab EXE
    do_sample.py reject --loeb-elab EXE    the invalid files in do_reject.txt

Each file imports one module and states definitions of it again under fresh names, in the scope
of the original. Lean must accept a definition alone, or the next one in the draw replaces it.
"""
import argparse
from collections import Counter
import json
from pathlib import Path
import random
import re
import subprocess
import tempfile

from compare import HERE, LEAN, SAME_TERMS, absolute, frontend, lines, report

SEED = 435
FILES, PER_FILE = 100, 3
# Definitions of Init, Std and Lean in the proportions 30, 60, 210.
SHARE = {"Init": 10, "Std": 20, "Lean": 70}


def lean(args, **kw):
    return subprocess.run([*LEAN, *map(str, args)], text=True, capture_output=True, **kw)


def modules(src, rng):
    out = []
    for top, count in SHARE.items():
        names = sorted(p for p in (src/top).rglob("*.lean") if re.search(r"\bdo\b", p.read_text()))
        rng.shuffle(names)
        out.append((top, count, names))
    return out


def header(raw, module):
    """The header of the module, which also imports everything of the module itself."""
    text = re.sub(rb"/-.*?-/|--[^\n]*", lambda m: b" " * len(m[0]), raw, flags=re.S)
    end = 0
    for m in re.finditer(rb"^\s*(module\b|prelude\b|(public\s+)?(meta\s+)?import\s+(all\s+)?[\w.\xc2-\xf4\x80-\xbf]+)", text, re.M):
        if text[end:m.start()].strip():
            break
        end = m.end()
    head = text[:end].decode().split("\n")
    kept = [" ".join(l.split()) for l in head if l.strip()]
    if "module" not in kept:
        kept.insert(0, "module")
    return "\n".join([*kept, f"import all {module}"]) + "\n"


def specimen(raw, cand, index):
    a, b = cand["range"]
    c, d = cand["name"]
    scopes = b"\n".join(raw[x:y] for x, y in cand["scopes"])
    name = f"doSpecimen{index}".encode()
    return (scopes + b"\n" + raw[a:c] + name + raw[d:b] + b"\n").decode()


def closed(text):
    """Close the scopes of one definition, so that the next one starts at the top level."""
    depth = []
    for line in text.splitlines():
        if m := re.match(r"(?:@\[[^\]]*\]\s*)?(?:public |meta |noncomputable )*(namespace|section)\b\s*(\S*)", line):
            depth.append(m[2] if not m[2].startswith("--") else "")
        elif re.match(r"end\b", line) and depth:
            depth.pop()
    return text + "".join(f"end {n}\n" for n in reversed(depth))


def accepts(path):
    return lean([path]).returncode == 0


def draw(args):
    prefix = Path(lean(["--print-prefix"]).stdout.strip())
    src = prefix/"src/lean"
    rng = random.Random(SEED)
    args.out.mkdir(parents=True, exist_ok=True)
    for top, count, names in modules(src, rng):
        done = 0
        for file in names:
            if done == count:
                break
            module = ".".join(file.relative_to(src).with_suffix("").parts)
            target = args.out/f"{top}{done:02}.lean"
            if target.exists():
                if json.loads(target.with_suffix(".json").read_text())["module"] == module:
                    done += 1
                continue
            found = lean(["--run", HERE/"do_candidates.lean", file, module])
            cands = [json.loads(l) for l in found.stdout.splitlines() if l.startswith("{")]
            rng2 = random.Random(f"{SEED}:{module}")
            rng2.shuffle(cands)
            raw = file.read_bytes()
            kept, origin = [], []
            for cand in cands[:8]:
                if len(kept) == PER_FILE:
                    break
                text = closed(specimen(raw, cand, len(kept) + 1))
                target.write_text(header(raw, module) + text)
                if accepts(target):
                    kept.append(text)
                    origin.append(raw[slice(*cand["name"])].decode())
            target.unlink(missing_ok=True)
            if len(kept) < PER_FILE:
                continue
            target.write_text(header(raw, module) + "\n".join(kept))
            if not accepts(target):
                target.unlink()
                continue
            target.with_suffix(".json").write_text(json.dumps(dict(module=module, definitions=origin)))
            done += 1
            print(target.name, module, *origin, flush=True)


def run(args):
    totals, causes = Counter(), Counter()
    for file in sorted(args.out.glob("*.lean")):
        if args.only and args.only not in file.name:
            continue
        origin = json.loads(file.with_suffix(".json").read_text())
        rows = {r["name"]: r for r in report(file, str(args.loeb_elab))["declarations"]}
        for i, name in enumerate(origin["definitions"], 1):
            hits = [r for n, r in rows.items() if re.search(rf"(^|\.)doSpecimen{i}$", n)]
            row = hits[0] if len(hits) == 1 else dict(result="error", reason="not in the reference")
            same = row["result"] in SAME_TERMS
            totals[file.name[:-7], same] += 1
            if not same:
                causes[row["result"], re.sub(r"\d+", "N", str(row["reason"]))[:150]] += 1
                print(f"{file.name}:{i} {origin['module']} {name}: {row['result']}: {str(row['reason'])[:200]}", flush=True)
    for (result, reason), n in causes.most_common():
        print(f"{n:4} {result}: {reason}")
    for top in sorted({t for t, _ in totals}):
        print(f"{top}: {totals[top, True]}/{totals[top, True] + totals[top, False]}")
    equal = sum(n for (_, same), n in totals.items() if same)
    print(f"equal: {equal}/{sum(totals.values())}")


def reject(args):
    cases = re.split(r"^-- case: (.*)\n", (HERE/"do_reject.txt").read_text(), flags=re.M)[1:]
    seen = Counter()
    with tempfile.TemporaryDirectory() as tmp:
        for i in range(0, len(cases), 2):
            file = Path(tmp).resolve()/f"Reject{i//2:02}.lean"
            file.write_text(cases[i+1])
            if accepts(file):
                raise SystemExit(f"Lean accepts: {cases[i]}")
            p = subprocess.run(frontend(str(args.loeb_elab), file), text=True, capture_output=True)
            bad = [r["status"] for r in lines(p.stdout) if "status" in r and r["status"] != "ok"]
            verdict = "FALSE ACCEPT" if not bad else "unsupported" if all(b.startswith("unsupported") for b in bad) else "rejected"
            seen[verdict] += 1
            if verdict != "rejected":
                print(f"{verdict}: {cases[i]}: {bad[:1]}")
    print(dict(seen))
    return int(seen["FALSE ACCEPT"] > 0)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("action", choices=("draw", "run", "reject"))
    ap.add_argument("--out", type=Path)
    ap.add_argument("--loeb-elab", type=absolute)
    ap.add_argument("--only", help="part of a file name")
    args = ap.parse_args()
    return dict(draw=draw, run=run, reject=reject)[args.action](args)


if __name__ == "__main__":
    raise SystemExit(main())
