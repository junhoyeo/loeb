# goals.py BINARY OUT.json [MODES] : each goal file (four theorems) minus its header, Lean and Loeb
import subprocess,sys,os,json,re,time,glob
binary,out=sys.argv[1:3]; modes=(sys.argv[3] if len(sys.argv)>3 else 'lean,aot,off').split(',')
d=os.path.expanduser('~/loeb-work/tmp-aot/goals/')
q=os.path.expanduser('~/loeb-refs/QUIET')
def run(mode,f):
    while os.path.exists(q): time.sleep(3)
    env=dict(os.environ); env.pop('LOEB_AOT',None)
    if mode=='off': env['LOEB_AOT']='0'
    cmd=['elan','run','leanprover/lean4:v4.35.0','lean',f] if mode=='lean' else [binary,f]
    try: p=subprocess.run(['/usr/bin/time','-l']+cmd,env=env,capture_output=True,text=True,timeout=180)
    except subprocess.TimeoutExpired: return dict(ok='timeout',ins=0,cpu=0,rss=0)
    e=p.stderr
    u,s=map(float,re.search(r'([\d.]+) user\s+([\d.]+) sys',e).groups())
    ins=int(re.search(r'(\d+)\s+instructions retired',e)[1])/1e9; rss=int(re.search(r'(\d+)\s+maximum resident',e)[1])/1e6
    if mode=='lean': ok='ok' if p.returncode==0 else 'FAIL '+(p.stdout+e)[:200]
    else:
        st=re.findall(r'"status":"([^"]*)"',p.stdout); bad=[x for x in st if x!='ok']; ok=f'{len(st)-len(bad)}/{len(st)}'+(' '+bad[0][:90] if bad else '')
    return dict(ok=ok,ins=ins,cpu=u+s,rss=rss,out=re.sub(r'"[a-z_]+_ms":[0-9.e-]+','',p.stdout) if mode!='lean' else '')
res=json.load(open(out)) if os.path.exists(out) else {}
only=sys.argv[4].split(',') if len(sys.argv)>4 else None
heads={}
for g in sorted(glob.glob(d+'[a-z]*.lean')):
    n=os.path.basename(g)[:-5]
    if only and n not in only: continue
    h=d+'H_'+n+'.lean'; key=open(h).read(); r=res.setdefault(n,{})
    for m in modes:
        if (m,key) not in heads: heads[m,key]=run(m,h)
        a,b=run(m,g),heads[m,key]
        r[m]=dict(ok=a['ok'],ins=a['ins']-b['ins'],cpu=a['cpu']-b['cpu'],total_cpu=a['cpu'],total_ins=a['ins'],rss=a['rss'])
        r[m]['hash']=hash(a.get('out',''))
    print(n,*(f"| {m} {r[m]['cpu']:.2f}s {r[m]['ins']:.2f}G tot {r[m]['total_cpu']:.1f}s {r[m]['ok']}" for m in modes),'| same' if 'aot' in r and 'off' in r and modes[-2:]==['aot','off'] and r['aot']['hash']==r['off']['hash'] else '',flush=True)
    for m in modes: r[m].pop('hash',None)
    json.dump(res,open(out,'w'),indent=1)
