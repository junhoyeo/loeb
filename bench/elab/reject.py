#!/usr/bin/env python3
"""Compare strict source verdicts against Lean 4.35.0 on reject_files.txt and on single-edit mutations."""
import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass
import hashlib
import json
from pathlib import Path
import random
import re
import shutil
import subprocess
import tempfile

HERE = Path(__file__).resolve().parent
SEED = 270435
TOKEN = re.compile(r"[^\W\d]\w*['?!]?|\d+|:=|=>|→|↦|[^\s]", re.UNICODE)
BINDER = re.compile(r"\([^()\[\]{}\n]+\s*:\s*[^()\[\]{}\n]+\)|\{[^()\[\]{}\n]+\}|\[[^()\[\]{}\n]+\]")
IDENT = re.compile(r"[^\W\d]\w*['?!]?")
KINDS = ('name','argument','literal','universe','binder kind','drop tactic','drop hypothesis','wrong type','duplicate name','wrong end')


@dataclass(frozen=True)
class Parent:
    label: str
    header: str
    declaration: str

    def file(self, decl, end='end MutationFixture'):
        return self.header + '\nnamespace MutationFixture\n' + decl + '\n' + end + '\n'


def fixtures(catalog, std, mathlib):
    for r in catalog:
        module = r['module']
        path = (mathlib if module.startswith('Mathlib.') else std).joinpath(*module.split('.')).with_suffix('.lean')
        raw = path.read_bytes()[r['start']:r['end']]
        if hashlib.sha256(raw).hexdigest() != r['sha256']:
            raise ValueError(f"source version differs: {module}:{r['name']}")
        decl = raw.decode()
        match = re.match(r'(theorem|lemma|def|abbrev)\s+' + re.escape(r['word']) + r'(?=[\s.{(\[])', decl)
        if not match:
            raise ValueError(f"missing declaration at selected span: {r['name']}")
        yield Parent(module + ':' + r['name'], r['preamble'], match[1] + ' specimen' + decl[match.end():])


def edits(p):
    d = p.declaration
    cut = d.find(':=')
    if cut < 0:
        return
    head, body = d[:cut], d[cut+2:]
    tokens = list(TOKEN.finditer(d))
    names = sorted({t[0] for t in tokens if IDENT.fullmatch(t[0]) and t[0] not in
                    ('by','fun','forall','def','lemma','abbrev','theorem','specimen','let','in','have','match','with')})
    def change(kind, a, b, replacements):
        for v in replacements:
            if v != d[a:b]:
                yield kind, p.file(d[:a]+v+d[b:])
    for t in tokens:
        if t.start() <= d.index('specimen')+7:
            continue
        if t[0] in names:
            yield from change('name', *t.span(), names + ['noSuchMutationIdentifier'])
            if t.start() > cut:
                yield from change('argument', *t.span(), ['_', 'True', '(id id)', '0', 'Prop'])
        if t[0].isdigit():
            yield from change('literal', *t.span(), ['0','1','2',str(int(t[0])+1),'true'])
        if t[0] in ('Sort','Type','Prop'):
            yield from change('universe', *t.span(), ['Prop','Type','Type 1','Sort 0','Sort 2','Sort mutationLevel'])
    for b in BINDER.finditer(head):
        for op,cl in [('(',')'),('{','}'),('[',']'),('⦃','⦄')]:
            yield from change('binder kind', *b.span(), [op+b[0][1:-1]+cl])
        yield from change('drop hypothesis', *b.span(), [''])
    for m in re.finditer(r'\bby\b',body):
        line = re.match(r'[^\n;⟩)]*',body[m.end():].lstrip(' \n'))
        if line and line[0]:
            at = body.index(line[0],m.end()) + cut+2
            yield from change('drop tactic', at, at+len(line[0]), [''])
    # The result ascription is the first colon at binder depth zero.
    depth = 0
    for t in TOKEN.finditer(head):
        if t[0] in ('(','{','[','⦃'): depth += 1
        elif t[0] in (')','}',']','⦄'): depth -= 1
        elif t[0]==':' and not depth:
            yield from change('wrong type',t.end(),cut,[' False ',' Nat ',' Type ',' True ',' Prop '])
            break
    yield 'duplicate name',p.file(d+'\n'+d)
    for end in ['end','end BadScope','end MutationFixture.BadScope','end MutationFixture\nend MutationFixture']:
        yield 'wrong end',p.file(d,end)


def files():
    """The sources that Löb once accepted and Lean refuses."""
    parts=re.split(r'^-- case: (.*)\n',(HERE/'reject_files.txt').read_text(),flags=re.M)[1:]
    return list(zip(parts[::2],parts[1::2],strict=True))


def verdict(argv, path, lean, timeout):
    try:
        p = subprocess.run([*argv,str(path)],text=True,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,timeout=timeout)
    except subprocess.TimeoutExpired:
        return 'timeout','timeout'
    msg = p.stdout.strip()
    if lean and p.returncode==0: return 'accept',msg
    if lean and p.returncode==1 and re.search(r':\d+:\d+: error(?:\([^)]*\))?:',msg): return 'reject',msg
    if not lean and p.returncode==0 and msg.splitlines()[-1:]==['checked: '+str(path)]: return 'accept',msg
    if not lean and p.returncode==1 and re.search(r':\d+:\d+: ',msg): return 'reject',msg
    if not lean and p.returncode==3 and 'not supported yet:' in msg: return 'unsupported',msg
    return 'tool failure',f'exit {p.returncode}: {msg}'


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--loeb',type=Path,required=True)
    ap.add_argument('--lean',default='lean',help='Lean 4.35.0 executable')
    ap.add_argument('--mathlib',type=Path,required=True)
    ap.add_argument('--catalog',type=Path,default=HERE/'reject-parents.json')
    ap.add_argument('--seed',type=int,default=SEED)
    ap.add_argument('--count',type=int,default=1000)
    ap.add_argument('--timeout',type=int,default=60)
    ap.add_argument('--output',type=Path,required=True,help='new directory for verdicts and false accepts')
    ap.add_argument('--files',action='store_true',help='only check reject_files.txt')
    ap.add_argument('--select-parents',type=Path,help='write only the baseline-validated source spans and stop')
    args=ap.parse_args()
    if args.count<1:ap.error('positive count required')
    lean=[str(Path(shutil.which(args.lean) or args.lean).resolve())]
    ver=subprocess.check_output([*lean,'--version'],text=True)
    if 'version 4.35.0,' not in ver:ap.error('Lean 4.35.0 required: '+ver)
    std=Path(subprocess.check_output([*lean,'--print-prefix'],text=True).strip())/'src/lean'
    loeb=[str(args.loeb.resolve()),'check']
    args.output.mkdir(parents=True,exist_ok=False)
    catalog=json.loads(args.catalog.read_text())
    groups=defaultdict(list)
    accepted=[]
    lost=[]
    seen=set()
    with tempfile.TemporaryDirectory() as tmp:
        file=Path(tmp)/'Check.lean'
        def run(src):
            file.write_text(src)
            return verdict(lean,file,True,args.timeout), verdict(loeb,file,False,args.timeout)
        wrong=0
        for name,src in [] if args.select_parents else files():
            (a,_),(b,bm)=run(src)
            if a!='reject':raise ValueError(f'Lean does not reject: {name}: {a}')
            if b not in ('reject','unsupported'):
                wrong+=1
                print('FALSE ACCEPT' if b=='accept' else 'TOOL FAILURE',name,bm,flush=True)
            elif b=='unsupported':print('unsupported:',name,bm,flush=True)
        if args.files:
            print(f'files: {len(files())}, wrong verdicts: {wrong}');return int(wrong>0)
        for row,parent in zip(catalog,fixtures(catalog,std,args.mathlib),strict=True):
            (a,am),(b,bm)=run(parent.file(parent.declaration))
            if a!=b or a!='accept':
                if args.select_parents and a in ('accept','reject') and b in ('accept','unsupported','reject'):continue
                if (a,b)!=('accept','unsupported'):
                    raise RuntimeError(f'baseline {parent.label}: {a} {am} / {b} {bm}')
                # Keep its mutations: the corpus stays the same on every revision.
                lost.append(dict(parent=parent.label,reason=bm))
                print('PARENT NO LONGER ACCEPTED',parent.label,bm,flush=True)
            else:
                accepted.append(row)
            if args.select_parents:continue
            for kind,src in edits(parent):
                digest=hashlib.sha256(src.encode()).hexdigest()
                if digest in seen:continue
                seen.add(digest)
                groups[kind].append((parent.label,src,digest))
        if args.select_parents:
            args.select_parents.write_text(json.dumps(accepted,ensure_ascii=False,indent=1)+'\n')
            print('accepted parents:',len(accepted));return 0
        # Round robin over operators; exhaust small classes and redistribute their quota.
        rng=random.Random(args.seed)
        for k in KINDS:
            if not groups[k]:raise ValueError('no candidate for '+k)
            rng.shuffle(groups[k])
        selected=[]
        while len(selected)<args.count:
            before=len(selected)
            for k in KINDS:
                if groups[k]:selected.append((k,*groups[k].pop()))
                if len(selected)==args.count:break
            if len(selected)==before:raise ValueError('not enough distinct mutations')
        counts=defaultdict(Counter)
        manifest = dict(seed=args.seed, count=args.count, lean=ver.strip(),
                        loeb_sha256=hashlib.sha256(args.loeb.read_bytes()).hexdigest(),
                        catalog_sha256=hashlib.sha256(args.catalog.read_bytes()).hexdigest(),
                        parents=len(catalog), accepted_parents=len(accepted), lost_parents=lost)
        (args.output/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
        with (args.output/'cases.jsonl').open('w') as log:
            for i,(kind,label,src,digest) in enumerate(selected):
                (a,am),(b,bm)=run(src)
                counts[kind][a,b]+=1
                row=dict(index=i,kind=kind,parent=label,sha256=digest,lean=a,loeb=b,lean_message=am,loeb_message=bm)
                log.write(json.dumps(row)+'\n');log.flush()
                if (a,b)==('reject','accept') or {a,b}.intersection({'timeout','tool failure'}):
                    (args.output/f'{i:04d}.lean').write_text(src)
        print('kind | Lean accept/Löb accept | Lean accept/Löb reject | Lean accept/unsupported | both reject | Lean reject/unsupported | FALSE ACCEPT | tool failure/timeout')
        for k in KINDS:
            c=counts[k];cells=[c[a,b] for a,b in [('accept','accept'),('accept','reject'),('accept','unsupported'),('reject','reject'),('reject','unsupported'),('reject','accept')]]
            print(k,*cells,sum(c.values())-sum(cells),sep=' | ')
        bad=wrong>0 or any(c['reject','accept'] or any(a in ('timeout','tool failure') or b in ('timeout','tool failure') for a,b in c) for c in counts.values())
        return 1 if bad else 2 if lost else 0


if __name__=='__main__':
    raise SystemExit(main())
