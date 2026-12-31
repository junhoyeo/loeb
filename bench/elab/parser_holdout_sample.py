"""Freeze three stratified samples before measuring or changing the parser."""
import argparse
import collections
import json
import random
from pathlib import Path

# Previous target files and modules directly used as implementation references.
EXCLUDED = set("""Init.Prelude Init.Core Init.Notation Init.Tactics Init.NotationExtra
Init.TacticsExtra Init.Simproc Init.ByCases Init.RCases Init.Coe Init.SizeOf Init.GetElem
Init.Meta.Defs Init.Data.Array.Basic Init.Data.List.Basic Init.Data.List.Notation
Init.BinderPredicates Init.Data.Range.Polymorphic.GetElemTactic Init.Conv Init.Syntax
Mathlib.Basic.Logic.Basic Mathlib.Logic.Function.Basic Mathlib.Data.List.Basic
Mathlib.Logic.Relation Mathlib.Logic.Function.Defs Mathlib.Basic.ExistsUnique
Mathlib.Tactic.Lemma Mathlib.Tactic.TermCongr Mathlib.Tactic.ByCases
Mathlib.Tactic.Contrapose Mathlib.Tactic.Use Mathlib.Data.Nat.Notation""".split())


def stratified(candidates, size, rng, key):
    groups = collections.defaultdict(list)
    for name in sorted(candidates):
        groups[key(name)].append(name)
    keys = sorted(groups)
    rng.shuffle(keys)
    for group in groups.values():
        rng.shuffle(group)
    result = []
    while len(result) < size:
        for k in keys:
            if groups[k]:
                result.append(groups[k].pop())
                if len(result) == size:
                    break
        if not any(groups.values()) and len(result) < size:
            raise ValueError("insufficient eligible files")
    rng.shuffle(result)
    return result


def create(lean, mathlib):
    modules = lambda root, prefix: {
        ".".join(p.relative_to(root).with_suffix("").parts)
        for p in (root / prefix).rglob("*.lean") if p.is_file()
    } - EXCLUDED
    core = modules(lean, "Init") | modules(lean, "Std")
    math = modules(mathlib, "Mathlib")
    def family(n):
        return n.split(".")[0 if not n.startswith("Mathlib.") else 1]
    def select(seed, a, b):
        rng = random.Random(seed)
        result = stratified(core, a, rng, family) + stratified(math, b, rng, family)
        core.difference_update(result)
        math.difference_update(result)
        rng.shuffle(result)
        return result
    tune = select(2026123101, 100, 200)
    final = select(2026123102, 33, 67)
    rng = random.Random(2026123103)
    macro = stratified([n for n in tune if not n.startswith("Mathlib.")], 16, rng, family)
    macro += stratified([n for n in tune if n.startswith("Mathlib.")], 34, rng, family)
    return dict(seeds=dict(tune=2026123101, final=2026123102, macro=2026123103),
                excluded=sorted(EXCLUDED), tune=tune, final=final, macro=macro)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("lean_sources", type=Path)
    ap.add_argument("mathlib", type=Path)
    args = ap.parse_args()
    print(json.dumps(create(args.lean_sources, args.mathlib), indent=2))
