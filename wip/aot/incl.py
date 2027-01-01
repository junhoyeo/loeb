# incl.py SAMPLE : inclusive share and self time, main thread; names of generated functions from the table
import re,sys
from collections import Counter
exec(open('selfcat4.py').read().split("def sub(")[0].replace('import sys,re; ','import sys,re;'))
exec('def kind'+open('selfcat4.py').read().split('def kind')[1].split("if __name__")[0])
st=[];inc=Counter();slf=Counter();tot=0;on=0;main=False
for l in open(sys.argv[1]):
    if l.startswith('Call graph'): on=1;continue
    if l.startswith('Total number'): break
    if on and re.match(r'^ +\d+ Thread_',l): main='main-thread' in l; st=[]; continue
    m=re.match(r'^([ +!:|]*)(\d+) (.*?)  \(in',l)
    if not on or not m or not main: continue
    d=len(m[1]);n=norm(m[3]);v=int(m[2])
    while st and st[-1][0]>=d: st.pop()
    if not st: tot+=v
    else: slf[st[-1][1]]-=v
    slf[n]+=v
    if not any(n==x[1] for x in st): inc[n]+=v
    st.append((d,n))
print('total',tot); k=Counter()
for n,v in slf.items(): k[kind(n)]+=v
print(' '.join(f'{a} {100*v/tot:.1f}%,' for a,v in k.most_common()))
print('SELF ',' '.join(f'{n} {100*v/tot:.1f}' for n,v in slf.most_common(45)))
print('INCL ',' '.join(f'{n} {100*v/tot:.1f}' for n,v in inc.most_common(400) if not re.match(r'rt\.(f\d|aot_part)',n) and v/tot<.9)[:3500])
