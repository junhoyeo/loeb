"""Compare a frozen parser to Lean. Resume at completed files, with at most two active files."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
import os
from pathlib import Path
import tempfile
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


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    for k in ['lean', 'mathlib', 'oracle', 'parser', 'out']:
        ap.add_argument('--'+k, type=Path, required=True)
    ap.add_argument('--manifest', type=Path, help='JSON module list or a manifest containing --phase')
    ap.add_argument('--phase', default='final')
    ap.add_argument('--jobs', type=int, choices=[1, 2], default=2)
    ap.add_argument('--cache', type=Path, help='reuse existing reference dumps; otherwise discard after each file')
    a = ap.parse_args()
    mods = list(library(a.lean,a.mathlib))
    if a.manifest:
        m = json.loads(a.manifest.read_text())
        mods = m if isinstance(m,list) else m[a.phase]
    if len(set(mods)) != len(mods):
        ap.error('duplicate module in manifest')
    provenance = dict(parser_sha256=digest(a.parser), oracle_sha256=digest(a.oracle),
                      lean=str(a.lean.resolve()), mathlib=str(a.mathlib.resolve()),
                      lean_path=os.environ['LEAN_PATH'],
                      modules_sha256=hashlib.sha256('\n'.join(mods).encode()).hexdigest(), files=len(mods))
    a.out.parent.mkdir(parents=True,exist_ok=True)
    marker = a.out.with_suffix(a.out.suffix+'.run.json')
    if marker.exists():
        if json.loads(marker.read_text()) != provenance:
            ap.error('refusing to resume a different parser, oracle, module list or search path')
    elif a.out.exists():
        ap.error('existing result file has no provenance')
    else:
        marker.write_text(json.dumps(provenance,indent=2)+'\n')
    old = [json.loads(line) for line in a.out.read_text().splitlines()] if a.out.exists() else []
    done = {r['module'] for r in old}
    if len(done)!=len(old) or not done.issubset(mods):
        ap.error('invalid or duplicate result rows')
    env = dict(os.environ, LEAN_SYSROOT=str(a.lean), LOEB_PARSER_PATH=os.environ['LEAN_PATH'])
    if a.cache: (a.cache/'oracle').mkdir(parents=True,exist_ok=True)

    def compare(mod):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d)
            args = SimpleNamespace(**vars(a))
            args.cache = a.cache or p
            (args.cache/'oracle').mkdir(exist_ok=True)
            args.macros = False
            args.probe_without_oracle = True
            return inspect(args, mod, False, env, p)

    with a.out.open('a') as f, ThreadPoolExecutor(max_workers=a.jobs) as pool:
        for row in pool.map(compare,(n for n in mods if n not in done)):
            print(json.dumps(row, ensure_ascii=False),file=f,flush=True)


if __name__ == '__main__':
    main()
