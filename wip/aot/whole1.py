import re,sys
exec(open('selfcat4.py').read().split("if __name__=='__main__'")[0])
F=sys.argv[1]; s=Counter();on=0
for l in open(F):
    if l.startswith('Sort by top of stack'): on=1;continue
    if on:
        m=re.match(r'^ +(.*?)  \(in .*?\) +(\d+)',l)
        if not m: break
        s[norm(m[1])]+=int(m[2])
for k in list(s):
    if re.search('mach_msg|semwait|cvwait|ulock|kevent',k): del s[k]
t=sum(s.values());k=Counter()
for n,v in s.items(): k[kind(n)]+=v
print(t,' '.join(f'{x} {100*v/t:.0f}%,' for x,v in k.most_common())); print(' '.join(f'{n} {100*v/t:.1f}' for n,v in s.most_common(45)))
st=[];inc=Counter();on=0
for l in open(F):
    if l.startswith('Call graph'): on=1;continue
    if l.startswith('Total number'): break
    m=re.match(r'^([ +!:|]*)(\d+) (.*?)  \(in',l)
    if not on or not m: continue
    n=norm(m[3]);d=len(m[1]);v=int(m[2])
    while st and st[-1][0]>=d: st.pop()
    if not any(x[1]==n for x in st): inc[n]+=v
    st.append((d,n))
print(' | '.join(f'{v} {n}' for n,v in inc.most_common(110) if not re.search(r'rt\.f\d+|aot_part',n)))
