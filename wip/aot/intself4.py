import sys,os,re
exec(open('selfcat4.py').read().split("if __name__=='__main__'")[0])
for g in sys.argv[1:]:
    K=max(int(m[1]) for m in (re.match(g+r'_(\d+)_on.sample',x) for x in os.listdir('share4')) if m)
    a,b=sub(f'share4/{g}_4_on.sample',0),sub(f'share4/{g}_{K}_on.sample',0); c=Counter({k:b[k]-a[k] for k in b}); t=sum(c.values())
    print('==',g,t,' '.join(f'{k} {100*v/t:.1f}' for k,v in c.most_common(45)))
