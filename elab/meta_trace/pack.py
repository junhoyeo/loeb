"""Translate tagged Lean DAG rows into typed rows for the Blood JSON reader."""
import gzip,json,pathlib,sys
P=pathlib.Path
tags="zero succ max imax param lm sort bvar const app lam pi let proj nat str fv mv".split()
def pack(r):
    names=[];ni={}
    def name(n):
        k=tuple(n)
        if k not in ni:ni[k]=len(names);names.append([('s'+x if isinstance(x,str) else 'n'+str(x)) for x in n])
        return ni[k]
    fids={};mids={};uids={}
    def slot(d,n):return d.setdefault(tuple(n),len(d))
    def bi(b):return ['default','implicit','strictImplicit','instImplicit'].index(b)
    def node(n):
        k,*v=n
        if k=='const':a=[name(v[0]),*v[1]]
        elif k in ('pi','lam'):a=[name(v[0]),bi(v[1]),*v[2:]]
        elif k=='let':a=[name(v[0]),*v[1:-1],int(v[-1])]
        elif k=='proj':a=[name(v[0]),*v[1:]]
        elif k=='param':a=[name(v[0])]
        elif k in ('mv','lm','fv'):a=[slot({'mv':mids,'lm':uids,'fv':fids}[k],v[0])]
        elif k in ('nat','str'):a=[len(lits)];lits.append(str(v[0]))
        else:a=v
        return [tags.index(k),*a]
    lits=[];nodes=list(map(node,r.get('nodes',[])));fs={}
    def ctx(rows):
        xs=[]
        for f,user,b,t,v,nd,kind in rows:
            i=slot(fids,f);xs.append(i);val=[name(user),bi(b),t,0 if v is None else v+1,int(nd),int(not kind.endswith('.default'))]
            if i in fs and fs[i]!=val: raise ValueError('local declaration changed')
            fs[i]=val
        return xs
    why=r.get('unsupported','')
    cfg=r.get('config',0);mode=r.get('mode')
    # These bits are restored in MetaState. Older traces lack the selected
    # zeta-delta locals; only allow those calls if there are no let locals.
    supported = 7 | 8 | 16 | 64 | 128 | 256 | 512 | 1024 | 65536
    if 'zetaSet' in r or not any(x[4] is not None for c in [r.get('locals',[])]+[m[7] for m in r.get('m',[])] for x in c):
        supported |= 32768
    if not why:
        if r['ok']=='exception':why='Lean exception (not a negative answer)'
        elif r['custom'] or r['pending'] or r['cap'] is not None:why='custom context or preexisting constraint'
        elif mode not in ('default','all','reducible','instances','implicit'):why='transparency '+mode
        elif (cfg ^ 7469825) & ~supported:why='nondefault meta configuration'
        elif r['md']:why='expression metadata'
    us=[None]*len(r.get('u',[]));ms=[None]*len(r.get('m',[]));local=ctx(r.get('locals',[]))
    for n,fresh,idx,d,v in r.get('u',[]):
        us[slot(uids,n)]=[int(fresh),idx,d,0 if v is None else v+1]
    for n,fresh,idx,user,dep,k,t,c,inst,v,delay,num,it in r.get('m',[]):
        if delay is not None or num:why=why or 'delayed or scope-argument metavariable'
        ms[slot(mids,n)]=dict(fresh=fresh,idx=idx,instance_typed=it,user=name(user),d=dep,k=['natural','synthetic','syntheticOpaque'].index(k.split('.')[-1]),t=t,ctx=ctx(c),inst=[slot(fids,f) for f in inst],v=0 if v is None else v+1)
    if len(fs)!=len(fids) or any(x is None for x in us+ms):why=why or 'missing input declaration'
    inst=[slot(fids,f) for f in r.get('localInst',[])]
    if r.get('de'):why=why or 'delayed assignment'
    return dict(scoped='moduleInst' in r,available=[name(n) for n in r.get('moduleInst',[])],op=r['op'],id=r['id'],ns=r.get('ns',0),reason=why,mode={'default':2,'reducible':0,'instances':1,'all':3,'implicit':4}.get(mode,2),config=cfg,d=r.get('d',0),ld=r.get('ld',0),names=names,nodes=nodes,lits=lits,fs=[fs.get(i,[]) for i in range(len(fids))],ms=ms,us=us,ctx=local,inst=inst,args=r.get('args',[]),has=r.get('ok') is True,stuck=r.get('ok')=='stuck',active=r.get('univApproxActive',False),zeta=[slot(fids,f) for f in r.get('zetaSet',[]) if tuple(f) in fids],out=0 if r.get('out') is None else r['out']+1,me=[[slot(mids,n),v] for n,v in r.get('me',[])],ue=[[slot(uids,n),v] for n,v in r.get('ue',[])])
if __name__=='__main__':
    f=P(sys.argv[1])
    for l in gzip.open(f,'rt') if f.suffix=='.gz' else f.open():
        if l.startswith('CALL '):l=l[5:]
        if not l.startswith('{'):continue
        r=json.loads(l)
        try:p=pack(r)
        except (IndexError,ValueError,KeyError) as e:p=pack(dict(op=r['op'],id=r['id'],unsupported=str(e)))
        print(json.dumps(p,ensure_ascii=False,separators=(',',':')))
