import subprocess,re
for r in range(40):
    o=subprocess.run(['blood','check','--all-errors'],capture_output=True,text=True); o=o.stdout+o.stderr
    hits=set(re.findall(r'service_wiring: this call needs `loeb\.rt\.LeanCall`.*?\((loeb\.[\w.]+)\) at ([\w/.]+):(\d+)',o))
    if not hits: print(o[:3000]); break
    n=0
    for q,f,line in hits:
        t=open(f).read().split('\n'); i=int(line)-1
        while i>=0 and not re.match(r'(pub |priv )?(fn|test) ',t[i]): i-=1
        s=t[i]
        if s.startswith('test') or 'needs' in s: print('MANUAL',f,line,q,s[:90],'|',t[int(line)-1].strip()[:140]); continue
        if '{ LeanCall }' in s: continue
        m=re.search(r'( fails ?\{[^}]*\})? ?\{\s*(.*\})?$',s)
        if ' fails' in s: t[i]=s.replace(' fails',' needs { LeanCall } fails',1)
        else: print('NOFAILS',f,line,s[:120]); continue
        n+=1; print('+',f,s[:80]); open(f,'w').write('\n'.join(t))
    if not n: break
