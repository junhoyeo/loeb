"""Two deterministic passes; sample evenly across each operation's call stream."""
import argparse, gzip, hashlib, json, os, pathlib, re, subprocess
P=pathlib.Path
MODULES=['Mathlib.Logic.Relation','Mathlib.Data.List.Basic','Mathlib.Order.Filter.Basic','Mathlib.Data.Finset.Lattice.Fold']
def census(log):
    m=re.search(r'^COUNTS (\d+) (\d+) (\d+)$',log,re.M)
    if not m: raise RuntimeError(log[-600:])
    return list(map(int,m.groups()))
def collect(exe,ml,out,quotas=(10000,10000,5000)):
    out.mkdir(exist_ok=True,parents=True)
    counts=[]
    def run(mod,settings,consume):
        file=ml.joinpath(*mod.split('.')).with_suffix('.lean')
        log=out/(mod+'.log')
        with log.open('w') as f:
            p=subprocess.Popen(['nice',exe,file,mod,*map(str,settings)],stdout=subprocess.PIPE,stderr=f,text=True)
            for line in p.stdout:
                if line.startswith('CALL '): consume(line[5:])
            if p.wait()!=0:raise RuntimeError(f'Lean rejected {mod}: see {log}')
        return census(log.read_text())
    for m in MODULES:counts.append(run(m,[0]*6,lambda _:None))
    totals=[sum(col) for col in zip(*counts)]
    if any(a<b for a,b in zip(totals,quotas)):raise ValueError((totals,quotas))
    seen=[0]*3
    for m,ns in zip(MODULES,counts):
        qs=[(a+n)*q//t-a*q//t for a,n,q,t in zip(seen,ns,quotas,totals)]
        seen=[a+b for a,b in zip(seen,ns)]
        stream=out/(m+'.jsonl.gz');got=[0]*3
        with gzip.open(str(stream)+'.tmp','wt',compresslevel=3) as f:
            def consume(line):
                obj=json.loads(line);got[obj['op']]+=1;f.write(line)
            check=run(m,ns+qs,consume)
        if check!=ns or got!=qs:raise RuntimeError(f'changed stream for {m}: {ns}/{check}, {qs}/{got}')
        os.replace(str(stream)+'.tmp',stream)
        print(m,ns,got,flush=True)
    (out/'census.json').write_text(json.dumps(dict(zip(MODULES,counts)),indent=2)+'\n')
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('exe',type=P);p.add_argument('mathlib',type=P);p.add_argument('out',type=P)
    p.add_argument('--equality-only',action='store_true',help='sample 20,000 equality calls without reduction or instance probes in the output')
    a=p.parse_args();collect(a.exe.resolve(),a.mathlib.resolve(),a.out.resolve(),(20000,0,0) if a.equality_only else (10000,10000,5000))
