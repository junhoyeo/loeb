# marginal.py BINARY OUT.json GOALS MODES : cost of one more theorem = (many copies - 4 copies) / difference
import subprocess,sys,os,json,re,time
binary,out,goals,modes=sys.argv[1:5]; other=sys.argv[5] if len(sys.argv)>5 else ''
B=os.path.expanduser('~/loeb-work/tmp-aot/'); q=os.path.expanduser('~/loeb-refs/QUIET')
lean=subprocess.run(['elan','run','leanprover/lean4:v4.35.0','lean','--print-prefix'],capture_output=True,text=True).stdout.strip()+'/bin/lean'
def files(n,k):
    t=open(B+f'goals/{n}.lean').read(); h=''.join(l for l in t.splitlines(True) if l.startswith('import')); body=t[len(h):].split('theorem ')[1]
    os.makedirs(B+'marg',exist_ok=True); p=B+f'marg/{n}_{k}.lean'
    open(p,'w').write(h+''.join('theorem '+body.replace(f'{n}_0',f'{n}_{i}') for i in range(k))); return p
def run(mode,f):
    while os.path.exists(q): time.sleep(3)
    env=dict(os.environ); env.pop('LOEB_AOT',None)
    if mode=='off': env['LOEB_AOT']='0'
    p=subprocess.run(['/usr/bin/time','-l',lean if mode=='lean' else other if mode=='mathlib' else binary,f],env=env,capture_output=True,text=True,timeout=300)
    e=p.stderr; u,s=map(float,re.search(r'([\d.]+) user\s+([\d.]+) sys',e).groups())
    st=re.findall(r'"status":"([^"]*)"',p.stdout); bad=[x for x in st if x!='ok']
    return int(re.search(r'(\d+)\s+instructions retired',e)[1])/1e9,u+s,(p.returncode!=0 if mode=='lean' else len(bad)),p.stdout
res=json.load(open(out)) if os.path.exists(out) else {}
for n in goals.split(','):
    r=res.setdefault(n,{}); outs={}
    for m in modes.split(','):
        k=100 if m=='lean' else 12
        a,b=run(m,files(n,4)),run(m,files(n,k)); r[m]=dict(ins=(b[0]-a[0])/(k-4),ms=1000*(b[1]-a[1])/(k-4),bad=a[2]+b[2],total=b[1]); outs[m]=re.sub(r'"[a-z_]+_ms":[0-9.e-]+','',b[3])
    s=f'{n:12}'+''.join(f" | {m} {r[m]['ins']*1000:7.0f} M {r[m]['ms']:6.0f} ms bad {r[m]['bad']}" for m in r)
    if 'lean' in r and 'aot' in r: s+=f" | aot/lean {r['aot']['ins']/r['lean']['ins']:.1f}x instr {r['aot']['ms']/max(r['lean']['ms'],.1):.1f}x cpu"
    if 'aot' in outs and 'mathlib' in outs: s+=' | '+('same' if outs['aot']==outs['mathlib'] else 'DIFFERENT')
    print(s,flush=True); json.dump(res,open(out,'w'),indent=1)
