import sys,collections
files=sys.argv[1:]
data=collections.defaultdict(lambda: collections.defaultdict(collections.Counter))
for f in files:
    for l in open(f,errors='replace'):
        if l.startswith('PF\t'):
            _,ph,k,n,name=l.rstrip('\n').split('\t',4)
            data[ph][k][name]+=int(n)
def cover(c,p):
    t=sum(c.values());a=0
    for i,(k,v) in enumerate(c.most_common()):
        a+=v
        if a>=p*t:return i+1
    return 0
tot=collections.Counter()
for ph in sorted(data):
    c=data[ph]['S'];tot.update(c)
    print(ph,'steps',sum(c.values()),'functions',len(c),'50/90/99/99.9%:',[cover(c,p) for p in(.5,.9,.99,.999)])
print('all functions',len(tot),[cover(tot,p) for p in(.5,.9,.99,.999)])
for ph in ('2init','3header','5tactic'):
    c=data[ph]['S'];t=sum(c.values());print('--',ph)
    for k,v in c.most_common(14):print(f'{100*v/t:5.1f}% {v:9d} {k[:150]}')
e=data['5tactic']['E'];t=sum(e.values());print('-- tactic externs',t)
for k,v in e.most_common(40):print(f'{100*v/t:5.1f}% {v:8d} {k[:100]}')
