"""Resumable held-out differential benchmark. One subprocess at a time."""
import argparse
from collections import Counter
import gzip
import json
import os
from pathlib import Path
import re
import sys
import shutil
import subprocess
import tempfile
from itertools import zip_longest

from parser_compare import commands
from parser_macro_compare import dump


def proc(cmd, directory, env):
    with (directory / 'stdout').open('wb') as out, (directory / 'stderr').open('wb') as err:
        try:
            argv = ['nice', *map(str, cmd)]
            # Use a fresh single-threaded launcher; preexec_fn is unsafe in a thread pool.
            if env.get('LOEB_COMPARE_FILE_LIMIT'):
                argv = [sys.executable, '-c',
                        'import os,resource,sys; n=int(sys.argv[1]); resource.setrlimit(resource.RLIMIT_FSIZE,(n,n)); os.execvp(sys.argv[2],sys.argv[2:])',
                        env['LOEB_COMPARE_FILE_LIMIT'], *argv]
            r = subprocess.run(argv, stdout=out, stderr=err, env=env,
                               timeout=float(env.get('LOEB_COMPARE_TIMEOUT', 240)))
            return r.returncode
        except subprocess.TimeoutExpired:
            return 124


def cached_oracle(cfg, mod, source, macro, env, tmp):
    cache = cfg.cache / 'oracle'
    tree = cache / (mod + '.syntax.gz')
    cases = cache / (mod + '.cases.gz')
    meta = cache / (mod + '.json')
    if meta.exists():
        return json.loads(meta.read_text()), tree, cases
    code = proc([cfg.oracle, source, mod, tmp/'tree', tmp/'cases' if macro else '-'], tmp, env)
    log = (tmp/'stderr').read_text(errors='replace')
    info = {}
    if code or not (tmp/'tree').exists():
        info.update(oracle_error=(next((line for line in log.splitlines() if 'error:' in line), log[-600:]) or f'exit {code}')[:600])
    else:
        m = re.search(r'^\s+parsing\s+([.\d]+)(ms|s|us|µs)\s*$', log, re.M)
        info['lean_ms'] = float(m[1]) * {'ms': 1, 's': 1000, 'us': .001, 'µs': .001}[m[2]] if m else None
        for name, path in [('tree', tree), ('cases', cases)]:
            if (tmp/name).exists():
                with (tmp/name).open('rb') as f, gzip.open(path, 'wb', compresslevel=1) as g:
                    shutil.copyfileobj(f, g)
        if macro:
            holes = re.search(r': (\d+) unfilled InfoTree holes', log)
            info['holes'] = int(holes[1]) if holes else None
            try:
                info['observed'] = sum(x[3] for l in (tmp/'stdout').read_text().splitlines()
                                       if (x := json.loads(l))[2])
            except (ValueError, IndexError):
                info['observed'] = None
    meta.write_text(json.dumps(info))
    return info, tree, cases


def compare_macro(cfg, mod, casepath, env, tmp):
    rows = []
    with gzip.open(casepath,'rt') as inp, (tmp/'input').open('w') as d, (tmp/'handlers').open('w') as hs:
        for line in inp:
            _, handler, before, _, after = json.loads(line)
            print(*dump(before), 'command', sep='\n', file=d)
            print(handler.replace('«','').replace('»',''), file=hs)
            rows.append((handler, after))
    if not rows:
        return dict(macro_total=0, macro_equal=0, macro_failures={})
    rc = proc([cfg.replay, mod, env['LOEB_PARSER_PATH'], tmp/'input', tmp/'handlers'],tmp,env)
    actual = (tmp/'stdout').read_text(errors='replace').split('command\n')
    if rc or actual.pop() or len(rows) != len(actual):
        return dict(macro_total=len(rows), macro_equal=0, macro_error=(tmp/'stderr').read_text(errors='replace')[-400:] or f'incomplete replay (exit {rc})')
    bad = Counter()
    for (handler, after), got in zip(rows,actual):
        if after is None or got != '\n'.join(dump(after))+'\n':
            bad[handler] += 1
    return dict(macro_total=len(rows), macro_equal=len(rows)-sum(bad.values()), macro_failures=dict(bad))


def inspect(cfg, mod, macro, env, tmp):
    root = cfg.mathlib if mod.split('.', 1)[0] == 'Mathlib' else cfg.lean / 'src/lean'
    source = root / (mod.replace('.','/')+'.lean')
    meta, path, cases = cached_oracle(cfg,mod,source,macro,env,tmp)
    row = dict(module=mod, **meta)
    if 'oracle_error' in row:
        if getattr(cfg, 'probe_without_oracle', False):
            timer = tmp/'time'
            run_env = dict(env, LOEB_PARSER_TIME=str(timer), LOEB_PARSER_MODULE=mod)
            rc = proc([cfg.parser,source],tmp,run_env)
            if not rc and timer.exists():
                row['unverified_parsed'], row['unverified_ns'] = map(int,timer.read_text().split())
                with (tmp/'stdout').open('rb') as stream:
                    row['unverified_eof'] = not any(line.startswith(b'error ') for line in stream)
            else:
                row['setup_error'] = (tmp/'stderr').read_text(errors='replace')[-300:] or f'exit {rc}; missing timer'
        return row
    if macro and cfg.macros:
        row.update(compare_macro(cfg,mod,cases,env,tmp))
    with gzip.open(path,'rt') as f:
        want = commands(f.read())
    if not want or not want[-1][-1].endswith(' Lean.Parser.Command.eoi 1'):
        return dict(**row, oracle_error='missing terminal command')
    want.pop()
    row['commands'] = len(want)
    timer = tmp/'time'
    env = dict(env, LOEB_PARSER_TIME=str(timer), LOEB_PARSER_MODULE=mod)
    rc = proc([cfg.parser,source],tmp,env)
    try:
        actual = commands((tmp/'stdout').read_text())
    except (ValueError, UnicodeError):
        actual = []
    if rc or not timer.exists():
        row['setup_error'] = (tmp/'stderr').read_text(errors='replace')[-300:] or f'exit {rc}; missing timer'
    else:
        n,ns = map(int,timer.read_text().split())
        row.update(contiguous_ns=ns,parsed=n)
    row['contiguous'] = 'setup_error' not in row and actual == want
    if row['contiguous']:
        return dict(**row, equal=len(want), attempted_ns=row['contiguous_ns'])
    offsets = tmp/'offsets'
    offsets.write_text(''.join(x[-1].split()[1]+'\n' for x in want))
    if timer.exists(): timer.unlink()
    iso = []
    if 'setup_error' not in row:
        rc = proc([cfg.parser,source,offsets],tmp,env)
        if timer.exists() and rc == 0:
            row['attempted_ns'] = int(timer.read_text().split()[1])
            try: iso = commands((tmp/'stdout').read_text())
            except (ValueError, UnicodeError): pass
        else:
            row['isolated_error'] = (tmp/'stderr').read_text(errors='replace')[-300:] or f'exit {rc}'
    row['equal'] = sum(a==b for a,b in zip(want,iso))
    data = source.read_bytes()
    causes = Counter()
    for j,(x,y) in enumerate(zip_longest(want,iso,fillvalue=[])):
        if x==y:continue
        root = x[-1].split() if x else []
        a,b = next(((a,b) for a,b in zip_longest(x,y) if a!=b),(None,None))
        if 'setup_error' in row: cause='parser setup/runtime failure'
        elif not y: cause='incomplete isolated parse'
        elif y[0].startswith('error '): cause='unsupported or rejected: '+root[3]
        else: cause='tree difference: '+root[3]
        causes[cause] += 1
        if 'first' not in row:
            pos=int(root[1]) if root else len(data)
            row['first'] = dict(index=j+1,byte=pos,kind=root[3] if root else 'extra',cause=cause,
                                expected=(a or '')[:120],actual=(b or '')[:120],snippet=data[pos:pos+160].decode(errors='replace'))
    row['causes']=dict(causes)
    return row


if __name__ == '__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for name in ['lean','mathlib','oracle','parser','replay','cache','out']:
        p.add_argument('--'+name, type=Path, required=True)
    p.add_argument('--phase',choices=['tune','final'],required=True)
    p.add_argument('--macros',action='store_true')
    p.add_argument('--limit',type=int,default=1000)
    p.add_argument('--retry-errors',action='store_true',help='retry setup failures after installing dependencies')
    cfg=p.parse_args()
    manifest=json.loads(Path(__file__).with_name('parser_holdout_files.json').read_text())
    for d in ['oracle','tmp']: (cfg.cache/d).mkdir(parents=True,exist_ok=True)
    records=[json.loads(l) for l in cfg.out.read_text().splitlines()] if cfg.out.exists() else []
    if cfg.retry_errors:
        retry = {r['module'] for r in records if r.get('oracle_error') or r.get('setup_error') or r.get('macro_error')}
        for r in records:
            if r.get('oracle_error'):
                (cfg.cache/'oracle'/(r['module']+'.json')).unlink(missing_ok=True)
        records=[r for r in records if r['module'] not in retry]
        cfg.out.write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in records))
    done={r['module'] for r in records}
    env=dict(os.environ,LEAN_SYSROOT=str(cfg.lean),LOEB_PARSER_PATH=os.environ['LEAN_PATH'])
    for mod in [n for n in manifest[cfg.phase] if n not in done][:cfg.limit]:
        with tempfile.TemporaryDirectory(dir=cfg.cache/'tmp') as d:
            row=inspect(cfg,mod,mod in manifest['macro'],env,Path(d))
        with cfg.out.open('a') as f:print(json.dumps(row,ensure_ascii=False),file=f,flush=True)
        print(mod, row.get('equal'),row.get('commands'),row.get('contiguous'), flush=True)
