"""Replay in bounded batches, preserving a verdict for every selected call."""
import argparse, collections, gzip, json, pathlib, subprocess, tempfile
from pack import pack
P=pathlib.Path
def replay(exe,module,roots,records,out):
    def batch(rows):
        with tempfile.NamedTemporaryFile('w',encoding='utf-8') as f:
            for row in rows:f.write(json.dumps(row,ensure_ascii=False,separators=(',',':'))+'\n')
            f.flush()
            try:
                r=subprocess.run(['nice',exe,module,roots,f.name],stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,timeout=120)
                got=list(map(json.loads,r.stdout.splitlines()))
            except subprocess.TimeoutExpired:got=[];r=None
            for i,a in enumerate(got):
                assert (a['op'],a['id'])==(rows[i]['op'],rows[i]['id']);out.write(json.dumps(a)+'\n')
            if len(got)==len(rows):
                if r is None or r.returncode:raise RuntimeError('failure after replay')
                return
            # Recreate the failing call in a fresh process before attributing the failure.
            if len(rows)==1:
                row=rows[0];out.write(json.dumps(dict(op=row['op'],id=row['id'],label='worker timeout' if r is None else 'worker failure',ns=0,lean_ns=row['ns']))+'\n')
            else:
                rest=rows[len(got):];k=(len(rest)+1)//2
                batch(rest[:k])
                if len(rest)>k:batch(rest[k:])
    buf=[]
    for line in records:
        r=json.loads(line)
        try:v=pack(r)
        except (IndexError,ValueError,KeyError) as e:v=pack(dict(op=r['op'],id=r['id'],unsupported=str(e)))
        buf.append(v)
        if len(buf)==512:batch(buf);buf=[]
    if buf:batch(buf)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('exe');p.add_argument('data',type=P);p.add_argument('out',type=P);p.add_argument('roots')
    a=p.parse_args();a.out.mkdir(parents=True,exist_ok=True)
    for src in sorted(a.data.glob('*.jsonl.gz')):
        mod=src.name.removesuffix('.jsonl.gz')
        with gzip.open(src,'rt') as f,(a.out/(mod+'.jsonl')).open('w') as o:replay(a.exe,mod,a.roots,f,o)
        print(mod,flush=True)
