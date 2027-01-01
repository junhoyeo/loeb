import sys,re
from collections import Counter
def kids(f,names):
    st=[];c=Counter();on=0;main=False
    for l in open(f):
        if l.startswith('Call graph'): on=1;continue
        if l.startswith('Total number'): break
        if on and re.match(r'^ +\d+ Thread_',l): main='main-thread' in l; continue
        m=re.match(r'^([ +!:|]*)(\d+) (.*?)  \(in',l)
        if not on or not m or not main: continue
        n=m[3]; q=re.match(r'blood\$loeb_loeb\.(.*?)(_[0-9a-f]{20,})?\$[0-9a-f]{32}$',n); n=re.sub(r'_[0-9a-f]{12,}$','',q[1]) if q else n
        d=len(m[1])
        while st and st[-1][0]>=d: st.pop()
        if st and st[-1][1] in names: c[st[-1][1],n[:60]]+=int(m[2])
        st.append((d,n))
    return c
B='share/'
for g in sys.argv[2:]:
    N=sys.argv[1].split(','); a,b=kids(B+f'{g}_4_on.sample',N),kids(B+f'{g}_12_on.sample',N); print(g)
    for k in sorted(b,key=lambda k:-(b[k]-a[k]))[:34]: print('  ',b[k]-a[k],a[k],*k)
