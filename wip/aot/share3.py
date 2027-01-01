# share.py BINARY OUT.json GOALS|all MODES : cost of one more theorem (12 copies - 4 copies) / 8 and its causes from samples
import subprocess,sys,os,json,re,time,importlib.util
from collections import Counter
binary,out,goals,modes=sys.argv[1:5]; K=int(sys.argv[5]) if len(sys.argv)>5 else 12; H=os.path.expanduser('~/'); B=H+'loeb-work/tmp-aot/share3/'
s=importlib.util.spec_from_file_location('g',H+'loeb-work/tmp-aot/m/runtime/aot_goals.py'); g=importlib.util.module_from_spec(s); s.loader.exec_module(g)
G={n:(i,b) for n,i,b in g.GOALS}
def path(n,k):
    p=B+f'{n}_{k}.lean'; i,b=G[n]
    open(p,'w').write(''.join(f'import {m}\n' for m in i.split())+''.join(f'theorem {n}_{j} {b}\n' for j in range(k))); return p
def tree(f):
    """inclusive counts of the outermost occurrence, exclusive chains: Counter of tuple of function names is too big, so count sets"""
    st=[];inc=Counter();tot=0;on=0;main=False
    for l in open(f):
        if l.startswith('Call graph'): on=1;continue
        if l.startswith('Total number'): break
        if on and re.match(r'^ +\d+ Thread_',l): main='main-thread' in l; continue
        m=re.match(r'^([ +!:|]*)(\d+) (.*?)  \(in',l)
        if not on or not m or not main: continue
        n=m[3]; q=re.match(r'blood\$loeb_loeb\.(.*?)(_[0-9a-f]{20,})?\$[0-9a-f]{32}$',n); n=re.sub(r'_[0-9a-f]{12,}$','',q[1]) if q else n
        d=len(m[1])
        while st and st[-1][0]>=d: st.pop()
        if not st: tot+=int(m[2])
        mark(st,n,int(m[2]),inc); st.append((d,n))
    return tot,inc
def mark(st,n,v,inc):
    if not any(n==x[1] for x in st): inc[n]+=v
def run(mode,n,k):
    while os.path.exists(H+'loeb-refs/QUIET'): time.sleep(2)
    env=dict(os.environ); env.pop('LOEB_AOT',None)
    if mode=='off': env['LOEB_AOT']='0'
    p=subprocess.Popen(['/usr/bin/time','-l',binary,path(n,k)],env=env,stdout=open(B+'o','w'),stderr=open(B+'e','w'))
    c=''
    for _ in range(200):
        c=subprocess.run(['pgrep','-P',str(p.pid)],capture_output=True,text=True).stdout.strip()
        if c: break
        time.sleep(.01)
    f=B+f'{n}_{k}_{mode}.sample'
    subprocess.run(['/usr/bin/sample',c,'90','4','-mayDie','-file',f],capture_output=True); p.wait()
    e=open(B+'e').read(); o=open(B+'o').read(); st=re.findall(r'"status":"([^"]*)"',o)
    u,s_=map(float,re.search(r'([\d.]+) user\s+([\d.]+) sys',e).groups())
    return dict(ins=int(re.search(r'(\d+)\s+instructions retired',e)[1])/1e6,ms=1000*(u+s_),bad=sum(x!='ok' for x in st)+(not st),sample=tree(f) if os.path.exists(f) else None,out=re.sub(r'"[a-z_]+_ms":[0-9.e-]+','',o))
res=json.load(open(out)) if os.path.exists(out) else {}
prev=json.load(open(H+'loeb-work/tmp-aot/share/t12.json')); prev.update(grind1=dict(on=dict(ins=30000)),grind2=dict(on=dict(ins=9000)),omega1=dict(on=dict(ins=685)))
for n in (list(G) if goals=='all' else goals.split(',')):
    outs=[]; K=min(64,max(8,4+int(30000/max(prev[n]['on']['ins'],1))))
    for m in modes.split(','):
        a,b=run(m,n,4),run(m,n,K); outs.append(b['out'])
        r=res.setdefault(n,{})[m]=dict(ins=(b['ins']-a['ins'])/(K-4),ms=(b['ms']-a['ms'])/(K-4),start=a['ins']-4*(b['ins']-a['ins'])/(K-4),k=K,bad=a['bad']+b['bad'])
        if a['sample'] and b['sample']: r['tot']=b['sample'][0]-a['sample'][0]; r['inc']={k:b['sample'][1][k]-a['sample'][1][k] for k in b['sample'][1] if b['sample'][1][k]-a['sample'][1][k]>=5}
    json.dump(res,open(out,'w'))
    print(n,*(f"{m} {res[n][m]['ins']:.0f}M {res[n][m]['ms']:.0f}ms bad {res[n][m]['bad']} samples {res[n][m].get('tot')}" for m in modes.split(',')),'same' if len(set(outs))==1 else 'DIFFERENT',flush=True)
