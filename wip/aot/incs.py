import sys,importlib.util,re
src=open('/Users/junhoyeo/loeb-work/tmp-aot/share.py').read(); code=src[src.index('def tree'):src.index('def run')]
from collections import Counter
exec(code)
B='/Users/junhoyeo/loeb-work/tmp-aot/share/'
g,m=sys.argv[1:3]; a=tree(B+f'{g}_4_{m}.sample'); b=tree(B+f'{g}_{sys.argv[4] if len(sys.argv)>4 else 12}_{m}.sample'); t=b[0]-a[0]; print(g,m,a[0],b[0])
d={k:b[1][k]-a[1][k] for k in b[1]}
for k,v in sorted(d.items(),key=lambda x:-x[1])[:int(sys.argv[3])]: print(f'{100*v/t:.1f}',k[:80])
