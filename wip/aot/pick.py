import sys,collections
out,files=sys.argv[1],sys.argv[2:]
S=collections.defaultdict(collections.Counter);C=collections.Counter()
for f in files:
    for l in open(f,errors='replace'):
        if l.startswith('PF\t'):
            _,ph,k,n,name=l.rstrip('\n').split('\t',4)
            if k=='S':S[ph][name]+=int(n)
            if k=='C':C[name]+=int(n)
keep=collections.Counter()
for ph,p in (('2init',.985),('3header',.9995),('4convert',.999),('5tactic',.9995),('oracle',1)):
    c=S[ph];t=sum(c.values());a=0
    for k,v in c.most_common():
        if a>=p*t:break
        a+=v
        if C[k]>1 or v>60 or ph=='oracle':keep[k]+=v
with open(out,'w') as o:
    for k in sorted(keep):o.write(k+'\n')
print(len(keep))
