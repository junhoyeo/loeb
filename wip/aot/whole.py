import sys,os,re
exec(open('selfcat4.py').read().split("if __name__=='__main__'")[0])
def whole(f):
    s=Counter();on=0
    for l in open(f):
        if l.startswith('Sort by top of stack'): on=1;continue
        if on:
            m=re.match(r'^ +(.*?)  \(in .*?\) +(\d+)',l)
            if not m: break
            s[norm(m[1])]+=int(m[2])
    return s
d,g=sys.argv[1:3]
K=max(int(m[1]) for m in (re.match(g+r'_(\d+)_on.sample',x) for x in os.listdir(d)) if m)
a,b=whole(f'{d}/{g}_4_on.sample'),whole(f'{d}/{g}_{K}_on.sample'); c=Counter({k:b[k]-a[k] for k in b}); t=sum(v for k,v in c.items() if 'mach_msg' not in k and 'semwait' not in k)
k=Counter()
for n,v in c.items(): k[kind(n)]+=v
print(d,g,t,' '.join(f'{x} {100*v/t:.0f}%,' for x,v in k.most_common())); print('   ',' '.join(f'{n} {100*v/t:.1f}' for n,v in c.most_common(60)))
