# isum.py ERR N : interpreter steps per function in the last request, and externs
import sys,collections
ph=[];S=collections.Counter();E=collections.Counter()
for l in open(sys.argv[1],errors='replace'):
    p=l.rstrip('\n').split('\t')
    if p[0]=='PHASE': ph.append((p[1],S,E)); S=collections.Counter();E=collections.Counter()
    elif p[0]=='PF': (S if p[2]=='S' else E)[p[4]]+=int(p[3])
tl=set(x.strip() for x in open('ui/runtime/aot_functions.txt'))
for w,s,e in ph: print(w,'steps',sum(s.values()),'functions',len(s),'externs/translated calls',sum(e.values()))
w,s,e=ph[-1]; t=sum(s.values()); a=0
for i,(k,v) in enumerate(s.most_common(int(sys.argv[2]))):
    a+=v; print(f'{v:9d} {100*v/t:5.1f} {100*a/t:5.1f}','T' if k in tl else ' ',k[:150])
