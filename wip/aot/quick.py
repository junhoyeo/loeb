# quick.py TREE_FOR_RUNTIME BIN.. : M instructions of one more theorem (from 4 and 4+N copies), some goals, in parallel
import subprocess,sys,os,re,importlib.util
from concurrent.futures import ThreadPoolExecutor
T=os.path.expanduser('~/loeb-work/tmp-aot/'); Q=T+'quick/'; os.makedirs(Q,exist_ok=True)
rt,bins=sys.argv[1],['./'+os.path.basename(b) for b in sys.argv[2:]]
TREE={'bin-vb':T+'vb','bin-vx':T+'vx','bin-vxm':T+'vx','bin-ub':T+'ub','bin-ux':T+'ux','bin-ud':T+'ud','bin-uy':T+'uy','bin-uxm':T+'ux','bin-uk1':T+'uk1','bin-uk2':T+'uk2','bin-ug':T+'ug','bin-uh':T+'ug'}
if os.environ.get('OFF'): bins=[x for b in bins for x in(b,b+':off')]
s=importlib.util.spec_from_file_location('g',os.path.expanduser('~/loeb-work/aot/runtime/aot_goals.py')); g=importlib.util.module_from_spec(s); s.loader.exec_module(g)
G={n:(i,b) for n,i,b in g.GOALS}
N=dict(omega1=20,linarith1=12,aesop2=16,ring1=12,gcongr1=12,normnum2=20,nlinarith1=5,grind2=2,grind1=1)
if os.environ.get('ALL'): N={n:N.get(n,3 if n.startswith('nl') else 12) for n in G if n!='simp1'}
if os.environ.get('G'): N={k:N.get(k,12) for k in os.environ['G'].split(',')}
def path(n,k):
    p=Q+f'{n}_{k}.lean'; i,b=G[n]
    open(p,'w').write(''.join(f'import {m}\n' for m in i.split())+''.join(f'theorem {n}_{j} {b}\n' for j in range(k))); return p
def run(a):
    b,n,k=a; env=dict(os.environ,LOEB_RUNTIME_DIR=TREE.get(os.path.basename(b).replace(':off',''),T+os.path.basename(b).replace(':off','')[4:])+'/runtime/compiled')
    if b.endswith(':off'): b=b[:-4]; env['LOEB_AOT']='0'
    while os.path.exists(os.path.expanduser('~/loeb-refs/QUIET')): __import__('time').sleep(1)
    p=subprocess.run(['/usr/bin/time','-l','nice',b,path(n,k)],capture_output=True,text=True,env=env)
    st=re.findall(r'"status":"([^"]*)"',p.stdout)
    return int(re.search(r'(\d+)\s+instructions retired',p.stderr)[1])/1e6,sum(x!='ok' for x in st)+(not st),re.sub(r'"[a-z_]+_ms":[0-9.e-]+','',p.stdout)
base={n:(1 if n=='grind1' else 2) for n in N}
jobs=[(b,n,k) for n in N for b in bins for k in(base[n],base[n]+N[n])]
with ThreadPoolExecutor(4) as ex: R=dict(zip(jobs,ex.map(run,jobs)))
print('goal'.ljust(12),*(os.path.basename(b).rjust(9) for b in bins))
for n in N:
    v=[(R[b,n,base[n]+N[n]][0]-R[b,n,base[n]][0])/N[n] for b in bins]; bad=sum(R[b,n,k][1] for b in bins for k in(base[n],base[n]+N[n])); same=len({R[b,n,base[n]+N[n]][2] for b in bins})==1
    print(n.ljust(12),*(f'{x:9.0f}' for x in v),'' if not bad else f'BAD {bad}','' if same else 'DIFFERENT')
