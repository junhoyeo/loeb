import re,sys
fix=lambda s:re.sub(r'(\["[a-z]+",\[)([^\]]*)\]',lambda m:m[1]+re.sub(r'(?<=,)\d+','N',m[2])+']',s)
for f in sys.argv[1].split():
    a=open(f'long-{f}-{sys.argv[2]}').read().splitlines()
    for b in sys.argv[3:]:
        c=open(f'long-{f}-{b}').read().splitlines(); d=[(x,y) for x,y in zip(a,c) if x!=y]
        print(f,b,'lines',len(a),len(c),'different',len(d),'beyond binder numbers',sum(fix(x)!=fix(y) for x,y in d))
