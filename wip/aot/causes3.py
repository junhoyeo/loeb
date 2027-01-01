# causes.py T.json : share of each cause in the cost of one more theorem, (12 copies) - (4 copies), main thread
import re,sys,json,os
from collections import Counter,OrderedDict
B=os.path.expanduser('~/loeb-work/tmp-aot/share3/')
def step(cat,n):
    if n=='elab.fr_update': return 'mirror'
    if n=='elab.compiled_service_request': return 'convert'
    if cat=='convert' and n in('rt.Vm.call_io','rt.Vm.call_boxed_io'): return 'tactic'
    if cat=='convert' and n in('elab.command_admit_tree','Kernel.check','elab.compiled_kernel_check','elab.bridge_lower'): return 'trial'
    if cat in('mirror','tactic') and n=='rt.add_value': return cat+'-kernel'
    if cat=='mirror' and n in('elab.fr_start','elab.rt_import','rt.Vm.run_init','elab.rt_module_inits','elab.projects_exists','rt.Vm.import_ir'): return 'start'
    if cat=='replay':
        if re.search('retain_t_|drop_t_|clone',n) or n in('elab.module_snapshot','elab.module_continue'): return 'copies'
        if n in('elab.elab_command','elab.command_runs_natively'): return 'native'
        if n=='elab.compiled_prepare_replay': return 'convert'
        if n=='elab.file_runtime_prepare': return 'mirror'
    if n in('elab.command_replay_tactics','elab.command_replay_attempts'): return 'replay'
    if n=='elab.command_run_at': return 'run'
    if cat=='run' and n in('elab.command_admit_tree','elab.module_prepare_admission'): return 'accept'
    return cat
def split(f):
    st=[];c=Counter();on=0;main=False
    for l in open(f):
        if l.startswith('Call graph'): on=1;continue
        if l.startswith('Total number'): break
        if on and re.match(r'^ +\d+ Thread_',l): main='main-thread' in l;st=[]; continue
        m=re.match(r'^([ +!:|]*)(\d+) (.*?)  \(in',l)
        if not on or not m or not main: continue
        n=m[3]; q=re.match(r'blood\$loeb_loeb\.(.*?)(_[0-9a-f]{20,})?\$[0-9a-f]{32}$',n); n=re.sub(r'_[0-9a-f]{12,}$','',q[1]) if q else n
        d=len(m[1]); v=int(m[2])
        while st and st[-1][0]>=d: st.pop()
        p=st[-1][1] if st else None; k=step(p or 'other',n)
        if p: c[p]-=v
        c[k]+=v; st.append((d,k))
    return c
COLS0=['mirror-kernel','mirror','tactic-kernel','tactic','trial','copies','native','convert','accept','start','replay','run','other']
COLS=[c for c in COLS0 if c not in('start','other','run')]
if __name__=='__main__':
    res=json.load(open(sys.argv[1]))
    for m in ('on','off'):
        print(m); print('goal'.ljust(12),'M instr',*(x.rjust(7)[:13] for x in COLS))
        for g,r in res.items():
            if m not in r: continue
            try: a,b=split(B+f'{g}_4_{m}.sample'),split(B+f'{g}_{r[m]['k']}_{m}.sample')
            except FileNotFoundError: continue
            t=sum(b[k]-a[k] for k in COLS); print(g.ljust(12),f"{r[m]['ins']:7.0f}",*(f"{100*(b[k]-a[k])/t:.0f}%".rjust(max(7,min(13,len(k)))) for k in COLS),t,'bad' if r[m]['bad'] else '')
