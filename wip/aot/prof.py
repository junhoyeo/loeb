# prof.py A.sample B.sample N : B-A, self and inclusive with callers hidden
import re,sys
from collections import Counter
def norm(n):
    n=re.sub(r'(_[0-9a-f]{20,})?\$[0-9a-f]{32}$','',n).replace('blood$loeb_loeb.',''); return re.sub(r'_[0-9a-f]{12,}$','',n)
def load(f):
    st=[];s=Counter();inc=Counter();on=0;main=False
    if f=='-': return s,inc
    for l in open(f):
        if l.startswith('Call graph'): on=1;continue
        if l.startswith('Total number'): break
        if on and re.match(r'^ +\d+ Thread_',l): main='main-thread' in l;st=[];continue
        m=re.match(r'^([ +!:|]*)(\d+) (.*?)  \(in',l)
        if not on or not m or not main: continue
        n=norm(m[3]); d=len(m[1]);v=int(m[2])
        while st and st[-1][0]>=d: st.pop()
        if st: s[st[-1][1]]-=v
        s[n]+=v
        if not any(x[1]==n for x in st): inc[n]+=v
        st.append((d,n))
    return s,inc
if __name__=='__main__':
    a,b=load(sys.argv[1]),load(sys.argv[2]); N=int(sys.argv[3]); s=b[0]-a[0]; i=b[1]-a[1]; t=sum(b[0].values())-sum(a[0].values())
    names={}
    import glob
    for f in glob.glob('/Users/junhoyeo/loeb-work/aot/.build/aot/src/runtime/aot_code_*.blood'):
        p=''
        for l in open(f):
            m=re.match(r'priv fn (f\d+)\(',l)
            if m and p.startswith('// '): names['rt.'+m[1]]=p[3:].strip()
            p=l
    print(t); 
    S=[f'{100*v/t:.1f} {names.get(n,n)[:52]}' for n,v in s.most_common(N)]; I=[f'{100*v/t:.1f} {names.get(n,n)[-60:]}' for n,v in i.most_common(400) if v<.97*t and 'aot_part' not in n][:N]
    for x,y in zip(S,I): print(x.ljust(60),y)
