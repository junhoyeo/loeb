#!/usr/bin/env python3
"""The Mathlib plan for the replay: the import graph, a sample of 120 modules and the full order.

Reads the headers of every `.olean` file on the module path of the built Mathlib (and of Lean
4.35.0 itself), keeps the modules that Mathlib needs, and writes a plan:

- `modules`: for each module its imports, its declarations by kind (theorems with their
  proofs, from the private parts), its size and the number of its transitive imports;
- `sample`: 120 modules spread over the top folders in proportion to their sizes, drawn
  with a fixed seed;
- `order`: all modules in the order of imports, each one after everything it imports.

    python3 bench/replay/mathlib_plan.py --lean-path /tmp/loeb-side/LEAN_PATH.txt --json plan.json
    python3 bench/replay/mathlib_plan.py --mathlib DIR --json plan.json
"""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import random
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathlib_olean import KINDS, Olean  # noqa: E402

TOOLCHAIN = "leanprover/lean4:v4.35.0"
LIB = Path(".lake/build/lib/lean")
ROOT_PACKAGE = "Mathlib"
SAMPLE = 120
SEED = 20261231
KIND_BY_CTOR = {k: i for i, k in enumerate(KINDS)}


def lean_prefix() -> Path:
    out = subprocess.run(["elan", "run", TOOLCHAIN, "lean", "--print-prefix"], check=True,
                         capture_output=True, text=True).stdout.strip()
    return Path(out)


def module_roots(mathlib: Path | None, lean_path: str | None) -> list[Path]:
    """The roots of the module path, in Lean's order: Mathlib and its packages, then Lean."""
    if lean_path:
        roots = [Path(p) for p in lean_path.split(os.pathsep) if p]
    elif mathlib is not None:
        packages = mathlib / ".lake/packages"
        if not packages.is_dir():
            packages = mathlib.parent
        roots = [mathlib / LIB] + sorted(p / LIB for p in packages.iterdir()
                                         if p != mathlib and (p / LIB).is_dir())
    else:
        sys.exit("error: give --lean-path FILE or --mathlib DIR")
    core = lean_prefix() / "lib/lean"
    if core not in roots:
        roots.append(core)
    return [r for r in roots if r.is_dir()]


def find_modules(roots: list[Path]) -> dict[str, Path]:
    """Module name to `.olean` file; the first root on the path wins, as in Lean."""
    found: dict[str, Path] = {}
    for root in roots:
        for path in sorted(root.rglob("*.olean")):
            if path.name.endswith((".olean.server", ".olean.private")):
                continue
            name = ".".join(path.relative_to(root).with_suffix("").parts)
            found.setdefault(name, path)
    return found


def scan(item: tuple[str, Path]) -> tuple[str, dict]:
    name, path = item
    try:
        with Olean(path) as module:
            counts = Counter(kind for _, kind in module.constants())
            public = Counter(kind for _, kind in module.public_constants())
            return name, {
                "imports": [list(imp) for imp in module.imports()],
                "counts": {k: counts[k] for k in KINDS},
                "public_axioms": public["axiom"],
                "extra": len(module.extra_names()),
                "bytes": module.bytes,
                "parts": len(module.parts),
                "is_module": module.is_module,
            }
    except (ValueError, OSError) as error:
        return name, {"error": str(error)}


def folder(name: str) -> str:
    """The top folder of a module: `Mathlib.Algebra`, `Init`, `Lean`, `Batteries`..."""
    limbs = name.split(".")
    return ".".join(limbs[:2]) if limbs[0] == ROOT_PACKAGE else limbs[0]


def reachable(roots: list[str], imports: dict[str, list[str]]) -> set[str]:
    seen: set[str] = set()
    stack = list(roots)
    while stack:
        name = stack.pop()
        if name in seen:
            continue
        seen.add(name)
        stack.extend(imports[name])
    return seen


def import_order(roots: list[str], imports: dict[str, list[str]]) -> list[str]:
    """Every module after its imports: a depth-first walk from the sorted roots."""
    order: list[str] = []
    done: set[str] = set()

    def visit(name: str, chain: set[str]):
        if name in done:
            return
        if name in chain:
            sys.exit(f"error: cyclic import through {name}")
        chain.add(name)
        for imp in imports[name]:
            visit(imp, chain)
        chain.remove(name)
        done.add(name)
        order.append(name)

    sys.setrecursionlimit(max(10000, len(imports) * 2))
    for name in roots:
        visit(name, set())
    return order


def closure_sizes(order: list[str], imports: dict[str, list[str]]) -> dict[str, int]:
    """The number of transitive imports of each module, with the modules of `order` only."""
    sizes: dict[str, set[str]] = {}
    for name in order:
        deps: set[str] = set()
        for imp in imports[name]:
            deps.add(imp)
            deps |= sizes.get(imp, set())
        sizes[name] = deps
    return {name: len(deps) for name, deps in sizes.items()}


def allocate(weights: dict[str, int], total: int) -> dict[str, int]:
    """`total` shares over the folders, in proportion to their weights and at least one each."""
    weight = sum(weights.values())
    if total < len(weights):
        sys.exit(f"error: a sample of {total} cannot cover {len(weights)} folders")
    share = {k: max(1, weights[k] * total // weight) for k in weights}
    remainders = sorted(weights, key=lambda k: (-(weights[k] * total % weight), k))
    while sum(share.values()) < total:
        share[remainders.pop(0)] += 1
    while sum(share.values()) > total:
        k = max(share, key=lambda k: (share[k], -weights[k]))
        if share[k] > 1:
            share[k] -= 1
    return share


def draw_sample(names: list[str], size: int, seed: int) -> list[str]:
    """`size` modules over the top folders: one share per folder, drawn with `seed`."""
    groups: dict[str, list[str]] = defaultdict(list)
    for name in sorted(names):
        groups[folder(name)].append(name)
    share = allocate({k: len(v) for k, v in groups.items()}, size)
    rng = random.Random(seed)
    sample = []
    for key in sorted(groups):
        sample.extend(rng.sample(groups[key], min(share[key], len(groups[key]))))
    return sorted(sample)


def build(found: dict[str, Path], workers: int) -> tuple[list[str], dict[str, dict], list[str]]:
    with ThreadPoolExecutor(workers) as pool:
        records = dict(pool.map(scan, found.items()))
    broken = sorted(n for n, r in records.items() if "error" in r)
    imports = {n: [imp[0] for imp in r["imports"]] for n, r in records.items() if "imports" in r}
    missing = sorted({imp for deps in imports.values() for imp in deps if imp not in imports})
    return broken, records, missing


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--lean-path", type=Path, help="file with LEAN_PATH, one root per line or ':'")
    parser.add_argument("--mathlib", type=Path, help="a built Mathlib checkout; its packages and Lean follow")
    parser.add_argument("--json", type=Path, required=True, help="where to write the plan")
    parser.add_argument("--cache", type=Path, help="keep the scan in this file and reuse it while the files do not change")
    parser.add_argument("--sample", type=int, default=SAMPLE, help="modules in the sample (default: %(default)s)")
    parser.add_argument("--seed", type=int, default=SEED, help="seed of the sample (default: %(default)s)")
    parser.add_argument("--workers", type=int, default=2, help="files read at once (default: %(default)s)")
    args = parser.parse_args(argv)

    lean_path = args.lean_path.read_text().strip() if args.lean_path else None
    roots = module_roots(args.mathlib.resolve() if args.mathlib else None, lean_path)
    found = find_modules(roots)
    stamps = {n: (p.stat().st_size, p.stat().st_mtime_ns) for n, p in found.items()}
    cached: dict = {}
    if args.cache and args.cache.is_file():
        saved = json.loads(args.cache.read_text())
        if saved.get("roots") == [str(r) for r in roots]:
            cached = {n: r for n, r in saved["modules"].items() if stamps.get(n) == tuple(r["stamp"])}
    todo = {n: p for n, p in found.items() if n not in cached}
    print(f"{len(found)} modules on {len(roots)} roots, {len(todo)} to read", file=sys.stderr)
    broken, records, missing = build(todo, args.workers)
    records.update(cached)
    for name, record in records.items():
        record["stamp"] = list(stamps[name])
    if args.cache and todo:
        args.cache.parent.mkdir(parents=True, exist_ok=True)
        args.cache.write_text(json.dumps({"roots": [str(r) for r in roots], "modules": records}) + "\n")

    good = {n: r for n, r in records.items() if "imports" in r and n not in broken}
    imports = {n: [imp[0] for imp in r["imports"]] for n, r in good.items()}
    for name in list(imports):
        imports[name] = [imp for imp in imports[name] if imp in imports]
    roots_of_scope = sorted(n for n in imports if n.split(".")[0] == ROOT_PACKAGE)
    scope = reachable(roots_of_scope, imports) if roots_of_scope else set(imports)
    order = import_order(roots_of_scope, imports) if roots_of_scope else import_order(sorted(imports), imports)
    closures = closure_sizes(order, imports)
    sample = draw_sample(order, args.sample, args.seed)

    by_folder: dict[str, dict] = {}
    for name in order:
        f = by_folder.setdefault(folder(name), {"modules": 0, "decls": 0, "thm": 0, "sample": 0})
        f["modules"] += 1
        f["decls"] += sum(good[name]["counts"].values())
        f["thm"] += good[name]["counts"]["thm"]
    for name in sample:
        by_folder[folder(name)]["sample"] += 1

    totals = Counter()
    for name in order:
        totals.update(good[name]["counts"])
    plan = {
        "lean": TOOLCHAIN, "roots": [str(r) for r in roots], "seed": args.seed, "sample_size": len(sample),
        "modules_found": len(found), "modules": records, "scope": len(order),
        "totals": dict(totals), "broken": broken, "missing_imports": missing,
        "folders": by_folder, "order": order, "closures": closures, "sample": sample,
    }
    args.json.parent.mkdir(parents=True, exist_ok=True)
    args.json.write_text(json.dumps(plan, indent=1, sort_keys=True) + "\n")

    print(f"{len(order)} modules need Mathlib's imports, {sum(totals.values())} declarations: "
          + ", ".join(f"{k} {totals[k]}" for k in KINDS))
    print(f"{len(found) - len(order)} modules on the path are not needed by Mathlib; "
          f"{len(broken)} unreadable, {len(missing)} imports without a file")
    print(f"sample of {len(sample)} with seed {args.seed}:")
    for key in sorted(by_folder):
        f = by_folder[key]
        print(f"  {key:22} {f['modules']:5} modules {f['decls']:7} declarations {f['thm']:7} theorems  sample {f['sample']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
