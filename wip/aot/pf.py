import sys,collections,glob,os
def load(f):
    S=collections.defaultdict(collections.Counter);E=collections.Counter()
    for l in open(f,errors='replace'):
        if l.startswith('PF\t'):
            _,ph,k,n,name=l.rstrip('\n').split('\t',4)
            if k=='S':S[ph][name]+=int(n)
            if k=='E' and ph=='5tactic':E[name]+=int(n)
    return S,E
def cover(c,p):
    t=sum(c.values());a=0
    for i,(k,v) in enumerate(c.most_common()):
        a+=v
        if a>=p*t:return i+1
    return 0
if __name__=='__main__':
    tot=collections.Counter();n=0;have=set(open('/Users/junhoyeo/loeb-work/aot/runtime/aot_functions.txt').read().split('\n'))
    for f in sorted(glob.glob('pf/*.pf')):
        S,E=load(f);b=os.path.basename(f)[:-3]
        if b=='simp1' and not S: continue
        c=S['5tactic'];t=sum(c.values()) or 1
        print(f"{b:12} "+' '.join(f"{p}={sum(S[p].values())/1e6:.1f}M" for p in sorted(S)),f"| tactic fns {len(c)} 90/99% {cover(c,.9)}/{cover(c,.99)} | in list {100*sum(v for k,v in c.items() if k in have)/t:.0f}%")
        for k,v in c.items(): tot[k]+=v/t
        n+=1
    print('all goals: functions',len(tot),{p:cover(tot,p) for p in(.5,.8,.9,.95,.98,.99,.995,.999)})
