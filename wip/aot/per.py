import re,sys
from collections import Counter
W=['Bridge.admit','fr_update','fr_commit','compiled_service_request','module_continue','State.clone','Clone_for','find_const','command_admit_tree','kernel_add','lean_elab_add','call_boxed_io','file_runtime_prepare']
for f in sys.argv[1:]:
    st=[];c=Counter();on=0;tot=0
    for l in open(f):
        if l.startswith('Call graph'): on=1;continue
        if l.startswith('Total number'): break
        m=re.match(r'^([ +!:|]*)(\d+) (.*?)  \(in',l)
        if not on or not m: continue
        n=re.sub(r'\$[0-9a-f]{32}$','',m[3]); d=len(m[1])
        while st and st[-1][0]>=d: st.pop()
        if not st: tot+=int(m[2])
        for w in W:
            if w in n and not any(w in x[1] for x in st): c[w]+=int(m[2])
        st.append((d,n))
    print(f.split('/')[-1],tot,{k:f'{100*v/tot:.0f}%' for k,v in c.most_common()})
