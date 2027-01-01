# mem.py LABEL TREE [BLOOD_JOBS] : cold build of the generated tree: peak of the process, and over time
import subprocess,sys,os,time,re,shutil,threading
T=os.path.expanduser('~/loeb-work/tmp-aot/'); label,tree=sys.argv[1:3]; env=dict(os.environ,BLOOD_OBJ_CACHE='0')
if len(sys.argv)>3: env['BLOOD_JOBS']=sys.argv[3]
src=T+tree; db=T+f'db-{label}'; shutil.rmtree(db,ignore_errors=True)
while os.path.exists(os.path.expanduser('~/loeb-refs/QUIET')): time.sleep(1)
t0=time.time(); p=subprocess.Popen(['/usr/bin/time','-l',os.path.expanduser('~/.blood/blood'),'--db',db,'--self-profile','build','loeb.elab.main','--release','-o',T+f'bin-mem-{label}'],cwd=src,env=env,stdout=open(T+f'mem-{label}.log','w'),stderr=subprocess.STDOUT)
S=[]
while p.poll() is None:
    kids=subprocess.run(['ps','-axo','pid=,ppid=,rss=,comm='],capture_output=True,text=True).stdout.splitlines()
    rows=[l.split(None,3) for l in kids]; mine={p.pid}; 
    for _ in range(4): mine|={int(r[0]) for r in rows if int(r[1]) in mine}
    v=sorted(((int(r[2])//1000,os.path.basename(r[3])) for r in rows if int(r[0]) in mine),reverse=True)[:4]; S.append((time.time()-t0,sum(x[0] for x in v),v)); time.sleep(.25)
shutil.rmtree(db,ignore_errors=True)
e=open(T+f'mem-{label}.log').read(); print(label,'real',re.search(r'([\d.]+) real',e)[1],'user',re.search(r'([\d.]+) user',e)[1],'peak GB',int(re.search(r'(\d+)\s+maximum',e)[1])/1e9,'sum peak MB',max(s[1] for s in S))
last=-9
for s in S:
    if s[0]-last>=2: last=s[0]; print(f'  {s[0]:5.1f}s {s[1]:5} MB',s[2][:3])
