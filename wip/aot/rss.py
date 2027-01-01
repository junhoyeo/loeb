# rss.py OUT : once in 0.5 s the processes of my builds over 100 MB
import subprocess,time,sys
t0=time.time(); f=open(sys.argv[1],'w')
while True:
    for l in subprocess.run(['ps','-axo','pid=,rss=,time=,command='],capture_output=True,text=True).stdout.splitlines():
        p,r,c,cmd=l.split(None,3)
        if int(r)>100000 and ('.blood' in cmd or 'clang' in cmd or '/ld' in cmd) and 'tmp-aot' in cmd+'tmp-aot' : f.write(f'{time.time()-t0:.1f} {p} {int(r)//1000} {c} {cmd[:140]}\n')
    f.flush(); time.sleep(.5)
