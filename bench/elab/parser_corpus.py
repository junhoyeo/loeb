"""Compare a frozen parser to Lean. Resume at completed files, with at most eight active files.

--compiled measures only modules whose direct imports have an .olean on LEAN_PATH; the
others are written to OUT.left-out.json and count as not measured. --budget SECONDS starts
no new file after that time and exits with 3 while files are left. Every row has the digest
of the parser, and a result file never mixes two parsers. A file that fails after the time
limit is measured again at the end, alone and with twice the limit.
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
import os
from pathlib import Path
import re
import sys
import tempfile
import threading
import time
from types import SimpleNamespace

from parser_holdout_run import inspect


def digest(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def library(lean, mathlib):
    for base, name in [(lean/'src/lean', 'Init'), (lean/'src/lean', 'Std'), (mathlib, 'Mathlib')]:
        if (base/(name+'.lean')).is_file():
            yield name
        yield from ('.'.join(p.relative_to(base).with_suffix('').parts)
                    for p in sorted((base/name).rglob('*.lean')))


def header_imports(text):
    code, depth = [], 0
    for part in re.split(r'(/-|-/|--.*)', text):
        if part == '/-':
            depth += 1
        elif part == '-/':
            depth = max(depth-1, 0)
        elif depth == 0 and not part.startswith('--'):
            code.append(part)
    text = ''.join(code)
    for line in filter(None, map(str.strip, text.splitlines())):
        if line in ('module', 'prelude'):
            continue
        m = re.fullmatch(r'(?:public )?(?:meta )?import (?:all )?(\S+)', line)
        if not m:
            return
        yield m[1]


def missing_imports(mod, lean, mathlib, roots, known):
    base = mathlib if mod.split('.', 1)[0] == 'Mathlib' else lean/'src/lean'
    result = []
    for name in header_imports((base/(mod.replace('.', '/')+'.lean')).read_text()):
        if name not in known:
            known[name] = any((r/(name.replace('.', '/')+'.olean')).is_file() for r in roots)
        if not known[name]:
            result.append(name)
    return result


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    for k in ['lean', 'mathlib', 'oracle', 'parser', 'out']:
        ap.add_argument('--'+k, type=Path, required=True)
    ap.add_argument('--manifest', type=Path, help='JSON module list or a manifest containing --phase')
    ap.add_argument('--phase', default='final')
    ap.add_argument('--jobs', type=int, choices=range(1, 9), default=2)
    ap.add_argument('--cache', type=Path, help='reuse existing reference dumps; otherwise discard after each file')
    ap.add_argument('--compiled', action='store_true', help='leave out modules with an import that is not compiled')
    ap.add_argument('--budget', type=float, help='start no new file after this many seconds')
    a = ap.parse_args()
    mods = list(library(a.lean,a.mathlib))
    if a.manifest:
        m = json.loads(a.manifest.read_text())
        mods = m if isinstance(m,list) else m[a.phase]
    if len(set(mods)) != len(mods):
        ap.error('duplicate module in manifest')
    selected = len(mods)
    left_out = {}
    if a.compiled:
        roots, known = [Path(p) for p in os.environ['LEAN_PATH'].split(':')], {}
        left_out = {m: gone for m in mods if (gone := missing_imports(m, a.lean, a.mathlib, roots, known))}
        mods = [m for m in mods if m not in left_out]
    provenance = dict(parser_sha256=digest(a.parser), oracle_sha256=digest(a.oracle),
                      lean=str(a.lean.resolve()), mathlib=str(a.mathlib.resolve()),
                      lean_path=os.environ['LEAN_PATH'],
                      modules_sha256=hashlib.sha256('\n'.join(mods).encode()).hexdigest(), files=len(mods))
    if a.compiled:
        provenance.update(selected=selected, left_out=len(left_out))
    a.out.parent.mkdir(parents=True,exist_ok=True)
    marker = a.out.with_suffix(a.out.suffix+'.run.json')
    if marker.exists():
        if json.loads(marker.read_text()) != provenance:
            ap.error('refusing to resume a different parser, oracle, module list or search path')
    elif a.out.exists():
        ap.error('existing result file has no provenance')
    else:
        marker.write_text(json.dumps(provenance,indent=2)+'\n')
        if a.compiled:
            a.out.with_suffix('.left-out.json').write_text(json.dumps(left_out, indent=0)+'\n')
    old = [json.loads(line) for line in a.out.read_text().splitlines()] if a.out.exists() else []
    done = {r['module'] for r in old}
    if len(done)!=len(old) or not done.issubset(mods):
        ap.error('invalid or duplicate result rows')
    env = dict(os.environ, LEAN_SYSROOT=str(a.lean), LOEB_PARSER_PATH=os.environ['LEAN_PATH'])
    if a.cache: (a.cache/'oracle').mkdir(parents=True,exist_ok=True)

    begin = time.monotonic()
    limit = float(env.get('LOEB_COMPARE_TIMEOUT', 240))
    slow_file = a.out.with_suffix('.slow.json')
    slow = json.loads(slow_file.read_text()) if slow_file.exists() else []
    deadline = begin + a.budget if a.budget is not None else float('inf')
    lock = threading.Lock()

    def compare(mod, last):
        if time.monotonic() > deadline:
            return False
        with tempfile.TemporaryDirectory() as d:
            p = Path(d)
            args = SimpleNamespace(**vars(a))
            args.cache = a.cache or p
            (args.cache/'oracle').mkdir(exist_ok=True)
            args.macros = False
            args.probe_without_oracle = True
            start = time.monotonic()
            row = inspect(args, mod, False, dict(env, LOEB_COMPARE_TIMEOUT=str(limit*2 if last else limit)), p)
        row.update(seconds=round(time.monotonic()-start, 1), parser_sha256=provenance['parser_sha256'])
        with lock:
            if not last and not row.get('contiguous') and row['seconds'] >= limit:
                slow.append(mod)
                slow_file.write_text(json.dumps(slow)+'\n')
                (args.cache/'oracle'/(mod+'.json')).unlink(missing_ok=True)
            else:
                with a.out.open('a') as f:
                    print(json.dumps(row, ensure_ascii=False), file=f)
        return True

    with ThreadPoolExecutor(max_workers=a.jobs) as pool:
        finished = all(list(pool.map(lambda m: compare(m, False), [m for m in mods if m not in done and m not in slow])))
    finished = finished and all([compare(m, True) for m in slow if m not in done])
    if not finished:
        print('time budget used; run the same command again', file=sys.stderr)
        raise SystemExit(3)


if __name__ == '__main__':
    main()
