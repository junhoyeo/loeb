# ksum.py ERR : what the session's kernel was asked, per request
import sys,collections
ph=0; cur=None; rows=[]; pd=collections.defaultdict(list); extra=[]
for l in open(sys.argv[1],errors='replace'):
    p=l.rstrip('\n').split('\t')
    if p[0]=='PHASE': ph+=1; cur=None
    elif p[0]=='PK':
        w=p[2].split(' ',2)
        if w[0]=='ASK': cur=dict(ph=ph,when=p[1],name=w[2].split(' ',0)[0],head=p[2],steps=collections.Counter(),n=collections.Counter(),big=[]); rows.append(cur)
        elif w[0] in('thm','def','opq','ax','ind'):
            t=cur if cur is not None else None
            if t is None: extra.append(p[2]); continue
            t['steps'][w[0]]+=int(w[1]); t['n'][w[0]]+=1; t['big'].append((int(w[1]),w[0],w[2]))
        else: extra.append(f'{ph} {p[1]} {p[2]}')
    elif p[0]=='PD':
        w=p[2].split(' ',2); pd[p[1]].append((int(w[1]),w[0],w[2]))
print('asks',len(rows))
for r in rows:
    own=r['big'][-1] if r['big'] else (0,'-','-'); dep=r['big'][:-1]
    print(r['ph'],r['when'],r['head'][:110],'| own',own[0],'| deps',len(dep),'steps',sum(x[0] for x in dep),dict(r['n']))
print('EXTRA',*extra[:40],sep='\n  ')
for n,v in pd.items(): print('driver',n,len(v),'consts',sum(x[0] for x in v),'steps; last',v[-1])
