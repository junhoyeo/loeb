import sys,collections
have=set(open('/Users/junhoyeo/loeb-work/aot/runtime/aot_functions.txt').read().split('\n'))
for g in sys.argv[1:]:
    S=collections.Counter();C=collections.Counter();E=collections.Counter();n=0
    for l in open(f'pt/{g}.pf',errors='replace'):
        if l.startswith('PF\t5tactic'):
            _,ph,k,v,name=l.rstrip('\n').split('\t',4); {'S':S,'C':C,'E':E}[k][name]+=int(v)
    t=sum(S.values()); print('==',g,'steps',t,'calls',sum(C.values()),'ext',sum(E.values()),'steps in listed fns',sum(v for k,v in S.items() if k.replace('._loeb_original','') in have or k in have))
    for k,v in S.most_common(25): print(f'  {100*v/t:.1f}% {v} calls {C[k]} {"LISTED" if k in have or k.replace("._loeb_original","") in have else ""} {k[-110:]}')
