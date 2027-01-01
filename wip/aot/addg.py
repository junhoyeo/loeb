# addg.py MB OUT : the functions that grind still interprets, best steps per byte first, up to MB of generated source
import re,glob,collections,sys
W=collections.Counter()
for f in('lie/c1.err','lie/c2.err'):
    req=[];S=collections.Counter()
    for l in open(f,errors='replace'):
        p=l.rstrip('\n').split('\t')
        if p[0]=='PHASE':
            if p[1]=='tactic': req.append(S)
            S=collections.Counter()
        elif p[0]=='PF' and p[2]=='S' and p[1]=='tactic': S[p[4]]+=int(p[3])
    c=req[-1]; t=sum(c.values())
    for k,v in c.items(): W[k]+=v/t/2
size={}
for f in glob.glob('gen-g/aot_code_*.blood'):
    parts=re.split(r'^// (.*)\n',open(f).read(),flags=re.M)
    for n,t in zip(parts[1::2],parts[2::2]): size[n]=len(t.split('priv fn aot_part')[0])+len(n)+4
have=sorted(((W[k]/s,k,s) for k,s in size.items() if k in W),reverse=True)
for b in (.25,.5,.75,1,1.5,2,3,float(sys.argv[1])):
    a=0;ks=[]
    for r,k,s in have:
        if a+s<=b*1e6: a+=s;ks.append(k)
    print(b,'MB',len(ks),'functions cover',round(sum(W[k] for k in ks),3))
if len(sys.argv)>2:
    L='ui/runtime/aot_functions.txt'; o=open(L).read().split('\n'); h=[x for x in o if x.startswith('#')]; old=[x for x in o if x and not x.startswith('#')]
    open(sys.argv[2],'w').write('\n'.join(h+sorted(set(old)|set(ks)))+'\n')
