import json,re,glob
rows=[]
for m in open('mods15.txt').read().split():
    pk={}
    for b in ('100000000','200000'):
        try: pk[b]=int(re.search(r'(\d+)\s+maximum',open(f'mem15/{m}.{b}.err').read())[1])/2**20
        except Exception: pk[b]=None
    try: t=json.loads(open(f'mem15/{m}.100000000.out').read().strip().split('\n')[-1])['totals']
    except Exception: print('pending',m); continue
    H=[h for h in t['heavy'] if h[1] and h[0]>6e6]
    top=max(t['heavy'])
    by=lambda h:(h[3]*96+h[4]*64+h[6]*64+h[7]*128+h[8]*8+h[9])/2**20
    print(f"{m.replace('Mathlib.','')}: {len(H)} heavy, peak {pk['100000000'] and round(pk['100000000'])} vs {pk['200000'] and round(pk['200000'])} MiB; max charged {max(map(by,t['heavy'])):.0f} MiB")
    rows+=[(h[0],h[3],h[4],h[5],h[6],h[7],h[8],h[9],round(by(h)),h[2],m) for h in H]
rows.sort(reverse=True); print(len(rows))
for r in rows[:16]: print(*r[:10])
json.dump(rows,open('rows52.json','w'))
print('terms/steps',max(r[1]/r[0] for r in rows),min(r[1]/r[0] for r in rows),'cache/steps',max(r[2]/r[0] for r in rows))
