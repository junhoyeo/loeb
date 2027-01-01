# lie.py : cost of bracket_leibniz_lie and of its plain grind call, Lean and two binaries, 4 runs at a time
import subprocess,os,re,time
from concurrent.futures import ThreadPoolExecutor
T=os.path.expanduser('~/loeb-work/tmp-aot/'); F=('None','Sorry','Plain','Whole'); N=('lean','bin-ub','bin-ux')
def run(a):
    name,f=a; env=dict(os.environ); path=f'{T}lie/{f}.lean'
    if name=='lean': cmd=['elan','run','leanprover/lean4:v4.35.0','lean',path]
    else:
        b=name.split(':')[0]; cmd=[T+b,path]; env['LOEB_RUNTIME_DIR']=T+b[4:6]+'/runtime/compiled'
        if b!=name: env['LOEB_AOT']='0'
    while os.path.exists(os.path.expanduser('~/loeb-refs/QUIET')): time.sleep(1)
    p=subprocess.run(['/usr/bin/time','-l','nice']+cmd,capture_output=True,text=True,env=env)
    u=re.search(r'([\d.]+) real\s+([\d.]+) user\s+([\d.]+) sys',p.stderr)
    open(f'{T}lie/{f}-{name}.out','w').write(p.stdout+p.stderr)
    bad=[x for x in re.findall(r'"status":"([^"]*)"',p.stdout) if x!='ok'] if name!='lean' else re.findall(r'error[^\n]*',p.stdout)
    return int(re.search(r'(\d+)\s+instructions retired',p.stderr)[1])/1e9,float(u[2])+float(u[3]),p.returncode,bad
J=[(n,f) for n in N for f in F]+[('bin-ub:off','Whole'),('bin-ux:off','Whole')]
with ThreadPoolExecutor(4) as ex: R=dict(zip(J,ex.map(run,J)))
for n,f in J: g,c,rc,bad=R[n,f]; print(f'  {n:10} {f:6} {g:8.1f} G {c:6.1f} s rc {rc} {bad or "all ok"}')
for n in N:
    for what,a,b in(('whole theorem','Whole','None'),('plain grind','Plain','Sorry')): print(f'{n:7} {what:14} {R[n,a][0]-R[n,b][0]:8.2f} G {R[n,a][1]-R[n,b][1]:6.1f} s CPU')
