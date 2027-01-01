# selfcat4.py GOAL K : self time below the tactic call in the VM, by kind and by function; B-A
import sys,re; sys.path.insert(0,'.')
exec(open('prof.py').read().split("if __name__")[0])
def sub(f,root):
    st=[];s=Counter();on=0;main=False;ins=[]
    for l in open(f):
        if l.startswith('Call graph'): on=1;continue
        if l.startswith('Total number'): break
        if on and re.match(r'^ +\d+ Thread_',l): main='main-thread' in l;st=[];continue
        m=re.match(r'^([ +!:|]*)(\d+) (.*?)  \(in',l)
        if not on or not m or not main: continue
        n=norm(m[3]); d=len(m[1]);v=int(m[2])
        while st and st[-1][0]>=d: st.pop()
        k=root_of(st,n)
        # charge runtime helpers to the nearest VM function too
        if k:
            if st and st[-1][2]: s[st[-1][1]]-=v
            s[n]+=v
        st.append((d,n,k))
    return s
def root_of(st,n): return (st and st[-1][2]) or (n in('rt.Vm.call_boxed_io','rt.Vm.call_io') and st and st[-1][1]=='elab.compiled_service_request')
def kind(n):
    if re.search(r'malloc|xzm|_free|madvise|buf_alloc|buf_free|cache_|buf_grow|buf_re|tlv_get|drop_t|retain_t|mach_vm|rv_|buf_copy|bzero|memset|memmove|memcpy|ensure|reserve',n): return 'memory of Blood'
    if n in('rt.run_step','rt.run_until_extern','rt.put','rt.ir_step','rt.arguments','rt.make_ctor','rt.finish_extern'): return 'interpreter'
    if re.search(r'^(admit|infer|whnf|is_def|replace|index_|inst|canon|check_|mk$|cache_put|reduce|lazy_delta|expr_hash|tc_|unfold)|elab\.',n): return 'kernel and .olean'
    if re.fullmatch(r'rt\.f\d+(_\d+)*',n): return 'translated code'
    if re.search(r'seek|Map|Set|probe|reindex',n): return 'hash tables'
    if n.startswith('rt.aot_'): return 'aot helpers'
    if n.startswith('rt.Vm.') : return 'Vm object access'
    if n.startswith('rt.') : return 'externs'
    return 'other'
if __name__=='__main__':
    for g in sys.argv[1:]:
        import os; K=max(int(m[1]) for m in (re.match(g+r'_(\d+)_on.sample',x) for x in os.listdir('share4')) if m)
        s=sub(f'share4/{g}_{K}_on.sample',0)-sub(f'share4/{g}_4_on.sample',0) if False else None
        a,b=sub(f'share4/{g}_4_on.sample',0),sub(f'share4/{g}_{K}_on.sample',0); c=Counter({k:b[k]-a[k] for k in b}); t=sum(c.values())
        k=Counter()
        for n,v in c.items(): k[kind(n)]+=v
        print(g,K,t,' '.join(f'{x} {100*v/t:.0f}%,' for x,v in k.most_common()))
