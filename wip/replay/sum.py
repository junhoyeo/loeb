import json,collections,sys,os
for d in sys.argv[1:]:
    rows={}
    for l in open(d+'/results.jsonl'):
        r=json.loads(l); rows[r['module']]=r
    c=collections.Counter(r['status'] for r in rows.values()); t=lambda k:sum(r.get(k,0) for r in rows.values())
    print(d,dict(c),{k:t(k) for k in('own','accepted','unsafe','partial','rejected','unsupported')},'cpu h %.2f'%(t('cpu_s')/3600))
    causes=collections.defaultdict(list)
    for r in rows.values():
        if r['status']!='complete':
            f=(r.get('failures') or [{}])[0]; e=f.get('error','') or r.get('error','')
            key=r['status']+' | '+('cycle' if 'cyclic' in e else 'deep' if 'deep compacted' in e else e[:90])
            causes[key].append(r['module']+' '+str(f.get('blocked_by') or f.get('name'))[:70])
    for k,v in sorted(causes.items(),key=lambda x:-len(x[1])): print('  ',len(v),k,v[:3])
