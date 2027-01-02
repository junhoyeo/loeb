#!/usr/bin/env python3
"""Replay installed Lean modules, checkpointing one result per module."""
import argparse
import asyncio
from collections import Counter
from fnmatch import fnmatchcase
from graphlib import TopologicalSorter
import hashlib
import json
import os
from pathlib import Path
import random
import shutil
import subprocess
import sys
import time

import psutil

TOOLCHAIN = 'leanprover/lean4:v4.35.0'
ROOTS = ('Init', 'Std', 'Lean')
COUNTS = ('accepted', 'rejected', 'unsupported')


def installed(lib):
    return sorted('.'.join(p.relative_to(lib).with_suffix('').parts)
                  for root in ROOTS
                  for p in [lib / f'{root}.olean', *(lib / root).rglob('*.olean')])


def import_order(prefix, names):
    # Use the toolchain's own header parser, including implicit Init imports.
    src = prefix / 'src/lean'
    graph = TopologicalSorter()
    for i in range(0, len(names), 200):
        batch = names[i:i + 200]
        paths = [src.joinpath(*n.split('.')).with_suffix('.lean') for n in batch]
        raw = subprocess.check_output(['nice', prefix / 'bin/lean', '--deps-json', *paths])
        headers = json.loads(raw)['imports']
        for name, header in zip(batch, headers, strict=True):
            if header['errors']:
                raise ValueError(f"{name}: {header['errors']}")
            graph.add(name, *(d['module'] for d in header['result']['imports']))
    return list(graph.static_order())


def select(prefix, args):
    names = installed(prefix / 'lib/lean')
    parents = {n[:i] for n in names for i, c in enumerate(n) if c == '.'}
    if args.seed is not None:
        order = names.copy()
        random.Random(args.seed).shuffle(order)
    else:
        order = import_order(prefix, names)
    selected = {n for n in names if any(fnmatchcase(n, p) for p in args.pattern)}
    if args.leanchecker:
        # Without --fresh leanchecker checks the entire prefix, not just its root.
        selected -= parents
    return [n for n in order if n in selected][:args.limit]


async def capture(stream, overflow):
    data = bytearray()
    while chunk := await stream.read(65536):
        if len(data) + len(chunk) > 1024 * 1024:
            overflow.set()
        if not overflow.is_set():
            data.extend(chunk)
    return data.decode(errors='replace').strip()


async def execute(cmd, timeout, mib):
    proc = await asyncio.create_subprocess_exec(
        'nice', *cmd,
        stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE)
    overflow = asyncio.Event()
    done = asyncio.gather(proc.wait(), capture(proc.stdout, overflow), capture(proc.stderr, overflow))
    deadline = time.monotonic() + timeout
    try:
        child = psutil.Process(proc.pid)
        while not done.done():
            if time.monotonic() >= deadline:
                return 'timeout', '', ''
            if child.memory_info().rss > mib * 1024**2:
                return 'memory', '', ''
            if overflow.is_set():
                return 'output limit', '', ''
            await asyncio.wait([done], timeout=0.1)
    except psutil.NoSuchProcess:
        pass
    finally:
        if proc.returncode is None:
            proc.kill()
        rc, out, err = await done
    if overflow.is_set():
        return 'output limit', '', ''
    return rc, out, err


def verdict(name, reference, rc, out, err):
    if isinstance(rc, str):
        return dict(status=rc)
    error = dict(status='error', cause=f'exit {rc}', detail=(err or out)[:400])
    if rc < 0:
        return error
    if reference:
        if rc == 0 and out == f'replaying {name}':
            return dict(status='complete')
        return error
    try:
        report = json.loads(out)
        if report['module'] != name or any(type(report[k]) is not int or report[k] < 0 for k in COUNTS):
            return error
        counts = {k: report[k] for k in COUNTS}
        if counts['rejected'] or counts['unsupported']:
            if report['complete'] is not False:
                return error
            status = 'rejected' if counts['rejected'] else 'unsupported'
            if not isinstance(report['cause'], str) or not report['cause']:
                return error
            if report['cause'].endswith(': Error.OutOfFuel'):
                return dict(status='fuel exhausted', accepted=counts['accepted'], target=report['target'][:200])
            return dict(status=status, cause=report['cause'][:200],
                        phase=report['phase'], target=report['target'][:200], **counts)
        if rc == 0 and report['complete'] is True:
            return dict(status='complete', **counts)
    except (KeyError, TypeError, ValueError):
        pass
    return error


def first_cause(row):
    cause = row.get('cause', row['status'])
    if cause.startswith('error: kernel rejected ') and ': Error.' in cause:
        # Group by error, retaining the declaration in the checkpoint.
        return cause.rsplit(': ', 1)[1]
    return cause


def summarize(results, reference, compare):
    counts = Counter(r['status'] for r in results)
    print(f'Modules: {len(results)}', dict(sorted(counts.items())))
    if not reference:
        print('Declarations:', {k: sum(r.get(k, 0) for r in results) for k in COUNTS})
    causes = Counter(first_cause(r) for r in results if r['status'] != 'complete')
    for cause, n in causes.most_common(15):
        print(f'{n:5}  {cause}')
    if compare:
        pairs = Counter()
        for row in results:
            path = compare / (row['module'] + '.json')
            if not path.is_file():
                continue
            ref = json.loads(path.read_text())
            if (ref['module'] != row['module'] or ref['run']['engine'] != 'leanchecker'
                    or ref['run']['toolchain'] != TOOLCHAIN):
                raise ValueError(f'incompatible reference: {path}')
            pair = (ref['status'], row['status'])
            pairs[pair] += 1
            if pair == ('complete', 'rejected'):
                print('Lean completed, Löb reported a rejection:', row['module'], row['cause'])
        print(f'Paired modules: {sum(pairs.values())} (leanchecker, Löb)', dict(pairs))


async def replay(args, names, binary, lib):
    args.out.mkdir(exist_ok=True, parents=True)
    stamp = {'toolchain': TOOLCHAIN, 'engine': 'leanchecker' if args.leanchecker else 'loeb',
             'sha256': hashlib.sha256(binary.read_bytes()).hexdigest(),
             'timeout': args.timeout, 'mib': args.mib}
    slots = asyncio.Semaphore(args.jobs)

    async def one(name):
        path = args.out / f'{name}.json'
        if path.exists():
            row = json.loads(path.read_text())
            if row['module'] != name or row['run'] != stamp:
                raise ValueError(f'incompatible cached result: {path}; use a new --out')
            return row
        if args.summary:
            return None
        async with slots:
            if shutil.disk_usage('/').free < 3 * 1024**3:
                raise SystemExit('Less than 3 GiB free; stopping.')
            start = time.monotonic()
            cmd = [binary, '-v', name] if args.leanchecker else [binary, name, lib]
            result = verdict(name, args.leanchecker, *await execute(cmd, args.timeout, args.mib))
            row = dict(module=name, run=stamp, seconds=round(time.monotonic() - start, 3), **result)
            tmp = path.with_suffix('.tmp')
            tmp.write_text(json.dumps(row, sort_keys=True) + '\n')
            tmp.replace(path)
            print(name, result['status'], result.get('cause', ''), file=sys.stderr, flush=True)
            return row

    rows = await asyncio.gather(*(one(n) for n in names))
    return [r for r in rows if r]


def positive(s):
    value = int(s)
    if value <= 0:
        raise argparse.ArgumentTypeError('expected a positive integer')
    return value


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('pattern', nargs='*', default=['*'], help='shell globs on dotted module names')
    p.add_argument('--seed', type=int, help='shuffle instead of import order')
    p.add_argument('--limit', type=positive)
    p.add_argument('--list', action='store_true')
    p.add_argument('--jobs', type=positive, default=1, help='modules at once, each with up to --mib of memory')
    p.add_argument('--timeout', type=positive, default=60, help='wall seconds per module')
    p.add_argument('--mib', type=positive, default=2048, help='RSS limit per module')
    p.add_argument('--out', type=Path, default=Path('.build/replay'))
    p.add_argument('--compare', type=Path, help='directory of leanchecker results')
    p.add_argument('--summary', action='store_true', help='only summarize existing results')
    engine = p.add_mutually_exclusive_group()
    engine.add_argument('--leanchecker', action='store_true', help='reference run (leaf modules only)')
    engine.add_argument('--binary', type=Path, default=Path('.build/loeb-replay-olean'))
    args = p.parse_args()
    prefix = Path(subprocess.check_output(
        ['elan', 'run', TOOLCHAIN, 'lean', '--print-prefix'], text=True).strip())
    lib = prefix / 'lib/lean'
    os.environ.update(PATH=f"{prefix}/bin:{os.environ['PATH']}", LEAN_PATH=str(lib), LEAN_NUM_THREADS='1')
    names = select(prefix, args)
    if not names:
        p.error('no matching modules')
    if args.list:
        print(*names, sep='\n')
        return
    binary = prefix / 'bin/leanchecker' if args.leanchecker else args.binary.resolve()
    if not binary.is_file() or not os.access(binary, os.X_OK):
        p.error(f'not an executable: {binary}')
    results = asyncio.run(replay(args, names, binary, lib))
    summarize(results, args.leanchecker, args.compare)
    print('Not run:', len(names) - len(results))
    return int(len(names) != len(results) or any(row['status'] != 'complete' for row in results))


if __name__ == '__main__':
    sys.exit(main())
