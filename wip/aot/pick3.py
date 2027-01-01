import glob,os,pf,collections,re,sys
budget=float(sys.argv[1])*1e6
nl=set(open('pf/notlean').read().split('\n'))
W=collections.Counter()
for f in sorted(glob.glob('pf/*.pf')):
    S,E=pf.load(f); b=os.path.basename(f)[:-3]; w=6 if b=='ListBasic' else 1
    for ph,pw in (('5tactic',w),('4convert',w*.05),('2init',.05),('3header',.05)):
        c=S[ph];t=sum(c.values())
        if t:
            for k,v in c.items(): W[k]+=pw*v/t
size={}
for f in glob.glob('/Users/junhoyeo/loeb-work/aot/.build/aot/src/runtime/aot_code_*.blood'):
    parts=re.split(r'^// (.*)\n',open(f).read(),flags=re.M)
    for n,t in zip(parts[1::2],parts[2::2]): size[n]=len(t.split('priv fn aot_part')[0])
t=sum(W.values()); have=[(W[k]/s,k,s) for k,s in size.items() if k in W and k not in nl]
have.sort(reverse=True); a=0;ks=[]
for r,k,s in have:
    if a+s>budget: continue
    a+=s; ks.append(k)
print(len(ks),'functions',a,'bytes cover',round(sum(W[k] for k in ks)/t,4),'of',round(sum(W[k] for _,k,_ in have)/t,4))
if len(sys.argv)>2:
    p='/Users/junhoyeo/loeb-work/aot/runtime/aot_functions.txt'; h=open(p).readline(); open(p,'w').write(h+'\n'.join(sorted(ks))+'\n')
