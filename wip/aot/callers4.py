# callers.py GOAL FUNC DEPTH : nearest callers of FUNC in the tactic
import sys,os,re
exec(open('selfcat4.py').read().split("if __name__=='__main__'")[0])
def go(f,fn,dp):
    st=[];c=Counter();on=0;main=False
    for l in open(f):
        if l.startswith('Call graph'): on=1;continue
        if l.startswith('Total number'): break
        if on and re.match(r'^ +\d+ Thread_',l): main='main-thread' in l;st=[];continue
        m=re.match(r'^([ +!:|]*)(\d+) (.*?)  \(in',l)
        if not on or not m or not main: continue
        n=norm(m[3]); d=len(m[1]);v=int(m[2])
        while st and st[-1][0]>=d: st.pop()
        k=root_of(st,n)
        if k and n==fn and not any(x[1]==fn for x in st): c[' < '.join(x[1] for x in st[::-1][:dp])]+=v
        st.append((d,n,k))
    return c
g,fn,dp=sys.argv[1],sys.argv[2],int(sys.argv[3])
K=max(int(m[1]) for m in (re.match(g+r'_(\d+)_on.sample',x) for x in os.listdir('share4')) if m)
b=go(f'share4/{g}_{K}_on.sample',fn,dp); b.subtract(go(f'share4/{g}_4_on.sample',fn,dp)); t=sum(b.values())
for k,v in b.most_common(22): print(v,k)
