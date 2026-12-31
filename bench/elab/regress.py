#!/usr/bin/env python3
"""Fail if a formerly successful command regresses in strict logs from the same six sources."""
import argparse
import json
import sys
from bisect import bisect_left
from pathlib import Path

MODULES = ('Init.Prelude', 'Init.Core', 'Mathlib.Basic.Logic.Basic', 'Mathlib.Logic.Function.Basic',
           'Mathlib.Data.List.Basic', 'Mathlib.Logic.Relation')


def load(folder, module):
    files = [folder / (module + suffix) for suffix in ('.strict.jsonl', '.jsonl')]
    path = next((p for p in files if p.is_file()), files[0])
    with path.open() as lines:
        header = json.loads(next(lines))
        source = Path(header['file'])
        if not source.as_posix().endswith('/' + module.replace('.', '/') + '.lean'):
            raise ValueError(f'{path}: source/module mismatch')
        rows = {}
        for line in lines:
            r = json.loads(line)
            span = (r['start'], r['end'])
            if span in rows or not isinstance(r['status'], str):
                raise ValueError(f'{path}: invalid command at {span}')
            rows[span] = r
    if not rows:
        raise ValueError(f'{path}: empty command log')
    return source.read_bytes(), rows


def compare(old, new):
    for span, a in old.items():
        if a['status'] != 'ok':
            continue
        b = new.get(span)
        names = set(a['names']) - set(b['names'] if b else ())
        if b is None or b['status'] != 'ok':
            yield span, a['name'], b['status'] if b else 'not reached or boundary changed'
        elif names:
            yield span, a['name'], 'no longer emitted: ' + ', '.join(sorted(names))
        else:
            known = {(m['attribute'],m['name']) for m in a.get('missing_generated',())}
            for m in b.get('missing_generated',()):
                if (m['attribute'],m['name']) not in known:
                    yield span, a['name'], 'new missing generator: ' + (m['name'] or m['attribute'])


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('old',type=Path)
    p.add_argument('new',type=Path)
    args = p.parse_args()
    failures = 0
    for module in MODULES:
        source, old = load(args.old,module)
        target, new = load(args.new,module)
        if source != target:
            raise ValueError(f'{module}: source files differ')
        newlines = [i for i,c in enumerate(source) if c==10]
        count = 0
        for (start,end), name, why in compare(old,new):
            label = name or source[start:end].decode().splitlines()[0][:80]
            print(f'{module}:{bisect_left(newlines,start)+1}: {label}: {why}')
            count += 1
        print(f'{module}: {count} regressions')
        failures += count
    return int(bool(failures))


if __name__ == '__main__':
    try:
        sys.exit(main())
    except (OSError,ValueError,KeyError,StopIteration) as e:
        sys.exit(f'incomplete regression comparison: {e}')
