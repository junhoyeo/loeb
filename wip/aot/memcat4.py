import sys,os,re
exec(open('selfcat4.py').read().split("if __name__=='__main__'")[0])
import subprocess
# memory self time: by function and by nearest rt caller
def mem(f):
    st=[];a=Counter();b=Counter();on=0;main=False
    for l in open(f):
        if l.startswith('Call graph'): on=1;continue
        if l.startswith('Total number'): break
        if on and re.match(r'^ +\d+ Thread_',l): main='main-thread' in l;st=[];continue
        m=re.match(r'^([ +!:|]*)(\d+) (.*?)  \(in',l)
        if not on or not m or not main: continue
        n=norm(m[3]); d=len(m[1]);v=int(m[2])
        while st and st[-1][0]>=d: st.pop()
        k=root_of(st,n)
        if k:
            if st and st[-1][2]:
                p=st[-1]
                if kind(p[1])=='memory of Blood': a[p[1]]-=v; b[p[3]]-=v
            who=n if kind(n)!='memory of Blood' else (st[-1][3] if st else '?')
            if re.fullmatch(r'rt\.f\d+(_\d+)*',who): who='translated'
            if kind(n)=='memory of Blood': a[n]+=v; b[who]+=v
            st.append((d,n,k,who))
        else: st.append((d,n,k,n))
    return a,b
for g in sys.argv[1:]:
    K=max(int(m[1]) for m in (re.match(g+r'_(\d+)_on.sample',x) for x in os.listdir('share4')) if m)
    a4,b4=mem(f'share4/{g}_4_on.sample');a,b=mem(f'share4/{g}_{K}_on.sample');a.subtract(a4);b.subtract(b4);t=sum(a.values())
    print('==',g,t);print('  ',' '.join(f'{k} {100*v//t}' for k,v in a.most_common(14)));print('  ',' '.join(f'{k} {100*v//t}' for k,v in b.most_common(22)))
