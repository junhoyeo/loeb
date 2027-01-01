import sys,re,collections
for f in sys.argv[1:]:
    c=collections.Counter();on=0
    for l in open(f,errors='replace'):
        if l.startswith('Sort by top'): on=1;continue
        if l.startswith('Binary Images'): break
        if on:
            m=re.match(r'\s+(.*?)\s+\(in (.*?)\)\s+(\d+)\s*$',l)
            if m and not re.search(r'wait|kevent|workq|__select|start_wqthread|__ulock',m[1]): c[m[1],m[2]]+=int(m[3])
    t=sum(c.values()) or 1
    g=collections.Counter()
    for (n,lib),v in c.items():
        k='interpreter' if re.search(r'ir::|interpreter',n) else 'alloc/rc' if re.search(r'alloc|free|lean_del|lean_dec|lean_inc|mark',n) else 'kernel C++' if n.startswith('lean::') else 'native Lean' if n.startswith(('l_','lp_','_l','lean_')) else 'other'
        g[k]+=v
    print(f.split('/')[-1],t,{k:f'{100*v/t:.1f}%' for k,v in g.most_common()})
    if len(sys.argv)<4: 
        for (n,lib),v in c.most_common(25): print('   ',v,n[:100])
