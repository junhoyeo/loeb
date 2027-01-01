#!/bin/sh
# mutread.sh NAME: the reader tests on a copy of the tree with one part of the reader taken out
export ELAN_HOME="$HOME/loeb-work/replay/.build/elan" PATH="$HOME/.blood:$HOME/.elan/bin:$PATH"
R="$HOME/loeb-work/replay/.build"; D="$R/data/mutread-$1"
rm -rf "$D"; mkdir "$D"; git -C "$R/reader" archive HEAD | tar -x -C "$D"; cp "$R/reader/elab/module_expr_tests.blood" "$D/elab/"
python3 - "$1" "$D" <<'P' || exit 1
import sys
m,d=sys.argv[1:]; E=d+'/elab/module_expr.blood'; I=d+'/elab/module_image.blood'
deep='    if depth > 512 { module_expr_parts(mut img, mut ns, mut ts, p)? }\n'
opened='                if open.contains(c) { fail module_bad(c) }\n'
order='    let p = module_slot(img,o,i)\n    if p % 2 == 0 && p >= o.addr { fail module_damaged(img,o.at) }\n'
def sub(f,a,b):
    t=open(f).read(); assert t.count(a)==1,(f,t.count(a)); open(f,'w').write(t.replace(a,b))
if m=='recursion': sub(E,deep,'')
if m=='limit': sub(E,deep,'    if depth > 512 { fail .Unsupported("deep compacted expression") }\n')
if m in('order','both'): sub(I,order,'    let p = module_slot(img,o,i)\n')
if m in('open','both'): sub(E,opened,'')
P
cd "$D"; sh ../q.sh blood test elab/module_expr_tests.blood --engine native --timeout 20 > out.txt 2>&1; c=$?
echo "== $1 exit $c"; grep -v advice out.txt | grep -E 'fail|picked|panic|trap|stack|timeout|error' | cut -c1-260 | head -8
