# pick2.py OUT_LEAN OUT_MATHLIB SHARE PROFILE... : functions that make SHARE of the steps of all phases, by owner
import sys,collections
ol,om,share,files=sys.argv[1],sys.argv[2],float(sys.argv[3]),sys.argv[4:]
S=collections.Counter()
for f in files:
    c=collections.Counter()
    for l in open(f,errors='replace'):
        if l.startswith('PF\t'):
            _,ph,k,n,name=l.rstrip('\n').split('\t',4)
            if k=='S':c[name]+=int(n)
    t=sum(c.values()) or 1
    for k,v in c.items():S[k]+=v/t  # every file has the same weight
    print(f.split('/')[-1],'steps',t,'functions',len(c))
t=sum(S.values());a=0;keep=[]
for k,v in S.most_common():
    if a>=share*t:break
    a+=v;keep.append(k)
print('kept',len(keep));open(ol,'w').write('\n'.join(sorted(keep))+'\n')
