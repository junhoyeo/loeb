"""Draw a disjoint stratified sample whose imports are compiled, before measuring it.

A module is eligible if no earlier manifest names it and each direct import has an
.olean on the search path. The second condition looks only at Lean's build: without
the imports there is no reference to compare with.
"""
import argparse
import json
import random
import re
from pathlib import Path

from parser_corpus import library
from parser_holdout_sample import EXCLUDED, stratified

IMPORT = re.compile(r'^(?:public )?(?:meta )?import (?:all )?(\S+)', re.M)


def named(value):
    if isinstance(value, str):
        yield value
    elif isinstance(value, dict):
        value = value.values()
    if isinstance(value, list) or not isinstance(value, (str, int)):
        for x in value:
            yield from named(x)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--lean', type=Path, required=True)
    p.add_argument('--mathlib', type=Path, required=True)
    p.add_argument('--path', required=True, help='search path of the reference')
    p.add_argument('--seed', type=int, required=True)
    p.add_argument('--earlier', type=Path, nargs='+', required=True)
    p.add_argument('--core', type=int, default=33)
    p.add_argument('--math', type=int, default=67)
    a = p.parse_args()
    seen = set(EXCLUDED)
    for f in a.earlier:
        seen.update(named(json.loads(f.read_text())))
    roots = [Path(r) for r in a.path.split(':')]

    def ready(mod):
        base = a.mathlib if mod.split('.')[0] == 'Mathlib' else a.lean / 'src/lean'
        text = (base / (mod.replace('.', '/') + '.lean')).read_text()
        return all(any((r / (n.replace('.', '/') + '.olean')).is_file() for r in roots) for n in IMPORT.findall(text))

    pool = [m for m in library(a.lean, a.mathlib) if m not in seen and '.' in m]
    good = [m for m in pool if ready(m)]
    rng = random.Random(a.seed)

    def family(n):
        return n.split('.')[1 if n.startswith('Mathlib.') else 0]
    result = stratified([m for m in good if not m.startswith('Mathlib.')], a.core, rng, family)
    result += stratified([m for m in good if m.startswith('Mathlib.')], a.math, rng, family)
    rng.shuffle(result)
    print(json.dumps(dict(seed=a.seed, exclude_manifests=[f.name for f in a.earlier], unseen=len(pool),
                          eligible=len(good), final=result), indent=2))


if __name__ == '__main__':
    main()
