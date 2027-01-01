# long.py FILE.. -- BIN[:off].. : run whole files with every binary, 3 at a time; compare output without times
import subprocess,sys,os,re,hashlib
from concurrent.futures import ThreadPoolExecutor
T=os.path.expanduser('~/loeb-work/tmp-aot/'); TREE={'bin-vb':'vb','bin-vx':'vx','bin-vxm':'vx','bin-final':'../aot','bin-vc':'vc','bin-vf':'vf','bin-ub':'ub','bin-ux':'ux','bin-ud':'ud','bin-uy':'uy','bin-uxm':'ux'}
i=sys.argv.index('--'); files,bins=sys.argv[1:i],[b.replace('./','') for b in sys.argv[i+1:]]
def run(a):
    f,b=a; n=b.split(':')[0]; env=dict(os.environ,LOEB_RUNTIME_DIR=T+TREE.get(n,n[4:])+'/runtime/compiled')
    if b.endswith(':off'): env['LOEB_AOT']='0'
    while os.path.exists(os.path.expanduser('~/loeb-refs/QUIET')): __import__('time').sleep(1)
    p=subprocess.run(['/usr/bin/time','-l','nice',T+n,f],capture_output=True,text=True,env=env)
    o=re.sub(r'"(import|parse|elab|kernel)_ms":[0-9.e-]+','',p.stdout)
    open(f'{T}long-{os.path.basename(os.path.dirname(f))}-{os.path.basename(f)}-{b}','w').write(o)
    st=re.findall(r'"status":"([^"]*)"',o); g=lambda k:int(re.search(r'(\d+)\s+'+k,p.stderr)[1])
    return o,{x:st.count(x) for x in set(st)},g('instructions retired')/1e9,g('maximum resident')/1e6,p.returncode
J=[(f,b) for f in files for b in bins]
with ThreadPoolExecutor(3) as ex: R=dict(zip(J,ex.map(run,J)))
for f in files:
    print(os.path.basename(os.path.dirname(f))+'/'+os.path.basename(f)); r0=R[f,bins[0]][0]
    for b in bins: o,st,g,m,rc=R[f,b]; print(f'  {b:14} {g:8.1f} G {m:6.0f} MB rc {rc} {st}','' if o==r0 else f'DIFFERENT in {sum(x!=y for x,y in zip(o.splitlines(),r0.splitlines()))} lines')
