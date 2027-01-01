# usage: gates2.sh BASE_COMMIT ; run in the working tree before a push
. ~/loeb-work/aot-env.sh; cd ~/loeb-work/aot; T=~/loeb-work/tmp-aot; P=$(elan run leanprover/lean4:v4.35.0 lean --print-prefix); L=$P/lib/lean; bad=0; no(){ echo "FAIL $*"; bad=1; }
rm -f .build/loeb-elab .build/loeb-aot .build/aot-check; quiet
blood check >/tmp/g.c 2>&1 || no check; blood lint 2>&1 | grep -E 'runtime/(aot|vm\.|file_runtime\.|lean_host\.|lean_math\.|lean_thread\.)' && no lint
for t in object extern extern_collections convert_expr projects_heap aot aot_expr vm vm_undo file_runtime lean_host lean_math lean_region lean_kernel_session lean_private projects_native projects_delayed projects_mapped projects_save; do nice blood test --engine native --timeout 180 runtime/${t}_tests.blood > $T/t-$t.txt 2>&1 && echo "$t $(tail -1 $T/t-$t.txt | cut -c1-60)" || no $t; done
quiet; nice blood build loeb.elab.main --release -o .build/loeb-elab > /tmp/g.s 2>&1 || no stub
/usr/bin/time -l sh runtime/aot_build.sh loeb.elab.main .build/loeb-aot > /tmp/b.log 2>&1 || no aot; grep -E "^skipped|wanted|maximum resident| real " /tmp/b.log | cut -c1-220
sh runtime/aot_build.sh loeb.aot_check.main .build/aot-check > /tmp/b2.log 2>&1 || no aotcheck
lim 60 .build/aot-check "$L:$T/oracle" VmOracle $T/oracle/all 2>&1 | tail -1 | grep agree || no oracle
lim 60 .build/aot-check "$L:$T/deep" VmDeep $T/deep/cases 2>&1 | tail -1 | grep agree || no deep
rm -rf $T/base3; mkdir $T/base3; git archive $1 | tar -x -C $T/base3; quiet; (cd $T/base3 && nice blood build loeb.elab.main --release -o $T/loeb-base3 >/tmp/g.b 2>&1) || no base
for f in Prelude Core; do for v in base:$T/loeb-base3 stub:.build/loeb-elab aot:.build/loeb-aot; do ( python3 bench/elab/compare.py $P/src/lean/Init/$f.lean --strict --loeb-elab ${v#*:} 2>/dev/null | grep -v 'command_evidence_id\|_ms"' > $T/g-${v%%:*}-$f ) & done; wait; for v in stub aot; do [ -s $T/g-base-$f ] && cmp -s $T/g-base-$f $T/g-$v-$f && echo "$f $v same as base" || no $f $v; done; done
for v in $T/loeb-base3 .build/loeb-elab .build/loeb-aot; do echo "live $v $(python3 runtime/live/check.py $v 2>&1 | tail -1 | cut -c1-160)"; done
quiet; sh $T/cmp2.sh $PWD/.build/loeb-aot $T/live/{Omega1,Grind,MOmega}.lean $T/goals/{nlinarith2,aesop2,normnum3}.lean $T/share/{g1one,g2one}.lean | tee /tmp/g.cmp; grep -q DIFFERENT /tmp/g.cmp && no cmp
echo "RESULT bad=$bad"
