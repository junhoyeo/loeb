#!/usr/bin/env python3
"""Count the derived instances of a sample of modules that equal Lean's.

  deriving_count.py draw SEED OUT.json [--avoid LIST.json|LIST.txt ...]
  deriving_count.py measure SAMPLE.json DIR --loeb-elab EXE [--jobs N]
  deriving_count.py count SAMPLE.json DIR

`draw` takes 27 modules of Lean, 12 of Std and 21 of Mathlib that have a deriving clause. An
instance is expected for every class and type of every deriving clause in the source text. It
counts only when compare.py finds the same term; an instance without a result counts as missing.
MATHLIB is the root of the Mathlib checkout."""
import argparse, collections, json, os, pathlib, random, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor

SHARES = (('Lean', 27), ('Std', 12), ('Mathlib', 21))
CLASSES = r'((?:@\[expose\]\s*)?[A-Z][\w.]*(?:\s+(?!for\b)[\w.]+)?(?:\s*,\s*(?:@\[expose\]\s*)?[A-Z][\w.]*(?:\s+(?!for\b)[\w.]+)?)*)'
CLAUSE = re.compile(r'(?<![\w`.])deriving\s+(?:noncomputable\s+)?(instance\s+)?' + CLASSES + r"(?:\s+for\s+([\w.\s,']+?)(?=\n\s*\n|\n\S|$))?")
HEAD = re.compile(r'(?:^|\n)\s*(?:@\[[^\]]*\]\s*)?(?:(?:public|private|protected|noncomputable|unsafe|meta|partial)\s+)*(?:structure|inductive|class inductive|class|def|abbrev)\s+([\w.«»\']+)')


def roots():
    prefix = pathlib.Path(subprocess.check_output(['lean', '--print-prefix'], text=True).strip())
    return prefix / 'src/lean', prefix / 'lib/lean', pathlib.Path(os.environ['MATHLIB'])


def source(m):
    src, _, mathlib = roots()
    return (mathlib if m.startswith('Mathlib.') else src) / (m.replace('.', '/') + '.lean')


TOKENS = re.compile(r"""/-.*?-/|--[^\n]*|'(?:\\[^']+|[^\\'\n])'|"(?:[^"\\]|\\.)*\"""", re.S)


def plain(path):
    """The source text without comments, characters and strings."""
    return TOKENS.sub(lambda m: '' if m[0][0] in '/-' else '0', path.read_text(errors='replace'))


def expected(text):
    """How often each class is derived for a type of this name; two namespaces can share a name."""
    out = collections.Counter()
    for d in CLAUSE.finditer(text):
        classes = [re.sub(r'@\[expose\]\s*', '', k).split()[0].split('.')[-1] for k in d.group(2).split(',') if k.strip()]
        if d.group(1):
            types = [x.split()[0].split('.')[-1] for x in (d.group(3) or '').split(',') if x.strip()]
        else:
            heads = HEAD.findall(text[:d.start()])
            types = [heads[-1].split('.')[-1]] if heads else []
        out.update((k, x) for k in classes for x in types)
    return out


def instance_of(name, want):
    """The expected instance with this name. Lean leaves out a type or a class that names the namespace."""
    parts = [re.sub(r'_[a-z]\w*$', '', p) if p.startswith('inst') else p for p in name.split('.')]
    for k, x in want:
        if parts[-1] == f'inst{k}{x[0].upper()}{x[1:]}' or (len(parts) > 1 and (parts[-1], parts[-2]) in ((f'inst{k}', x), (f'inst{x}', k))):
            return k, x
    return None


def draw(a):
    src, lib, mathlib = roots()
    avoid = set()
    for f in a.avoid:
        avoid |= set(re.findall(r'(?:Init|Lean|Std|Mathlib)(?:\.[\w\']+)+', pathlib.Path(f).read_text()))
    rng, pick, pool = random.Random(a.seed), [], {}
    for group, n in SHARES:
        root, objects = (mathlib, mathlib / '.lake/build/lib/lean') if group == 'Mathlib' else (src, lib)
        rows = []
        for p in sorted((root / group).rglob('*.lean')):
            rel = p.relative_to(root)
            m = '.'.join(rel.with_suffix('').parts)
            if m not in avoid and (objects / rel.with_suffix('.olean')).is_file() and expected(plain(p)):
                rows.append(m)
        pool[group] = len(rows)
        pick += sorted(rng.sample(rows, n))
    out = {'seed': a.seed, 'pool': pool, 'avoided': len(avoid), 'modules': pick}
    pathlib.Path(a.out).write_text(json.dumps(out, indent=1) + '\n')
    print(pool, len(pick))


def measure(a):
    out = pathlib.Path(a.dir)
    out.mkdir(parents=True, exist_ok=True)

    def one(m):
        extra = ['--mathlib', os.environ['MATHLIB']] if m.startswith('Mathlib.') else []
        cmd = [sys.executable, str(pathlib.Path(__file__).with_name('compare.py')), str(source(m)), '--strict', '--details', '--loeb-elab', a.loeb_elab] + extra
        try:
            p = subprocess.run(cmd, capture_output=True, text=True, timeout=900)
            json.loads(p.stdout)
        except (subprocess.TimeoutExpired, ValueError):
            return f'{m} no result'
        (out / f'{m}.json').write_text(p.stdout)
        return f'{m} measured'

    with ThreadPoolExecutor(a.jobs) as ex:
        for line in ex.map(one, json.loads(pathlib.Path(a.sample).read_text())['modules']):
            print(line, flush=True)


def count(a):
    inst, why, wrong, total = collections.Counter(), collections.Counter(), [], collections.Counter()
    for m in json.loads(pathlib.Path(a.sample).read_text())['modules']:
        want, f = expected(plain(source(m))), pathlib.Path(a.dir) / f'{m}.json'
        if not f.is_file():
            inst['no result'] += want.total()
            print(f'{m:62} no result, {want.total()} instances')
            continue
        d, seen, here = json.loads(f.read_text()), collections.Counter(), collections.Counter()
        total.update(d['counts'])
        for r in {r['name']: r for r in d['verified'] + d['declarations']}.values():
            if r['result'] == 'different type':
                wrong.append((m, r['name']))
            key = instance_of(r['name'], want)
            if key is None:
                continue
            seen[key] += 1
            state = 'equal' if r['result'].startswith('same term') else r['result']
            here[state] += 1
            if state != 'equal':
                why[(key[0], state, r['reason'][:100])] += 1
        for (k, x), n in (want - seen).items():
            here['name not found'] += n
            why[(k, 'name not found', f'{m}: {x}')] += n
        if seen.total() > want.total():
            print(f'{m}: more names than derived instances', dict(seen - want))
        inst += here
        print(f'{m:62}', dict(here))
    n = sum(inst.values())
    print('instances', dict(inst), f"{inst['equal']} of {n}, {100 * inst['equal'] / max(n, 1):.1f}%")
    same = sum(v for k, v in total.items() if k.startswith('same term'))
    print('declarations', {k: v for k, v in total.items() if v}, f'{same} of {sum(total.values())}')
    print('different type', len(wrong), *wrong, sep='\n  ')
    if a.reasons:
        for k, v in why.most_common():
            print(v, *k)


p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
sub = p.add_subparsers(required=True)
q = sub.add_parser('draw'); q.set_defaults(run=draw); q.add_argument('seed', type=int); q.add_argument('out'); q.add_argument('--avoid', nargs='*', default=[])
q = sub.add_parser('measure'); q.set_defaults(run=measure); q.add_argument('sample'); q.add_argument('dir'); q.add_argument('--loeb-elab', required=True); q.add_argument('--jobs', type=int, default=2)
q = sub.add_parser('count'); q.set_defaults(run=count); q.add_argument('sample'); q.add_argument('dir'); q.add_argument('--reasons', action='store_true')
a = p.parse_args()
a.run(a)
