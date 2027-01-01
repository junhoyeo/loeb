. ~/loeb-work/aot-env.sh; cd ~/loeb-work/aot; T=~/loeb-work/tmp-aot; L=$(elan run leanprover/lean4:v4.35.0 lean --print-prefix)
rm -rf $T/base2; mkdir $T/base2; git archive 86ec84a | tar -x -C $T/base2; quiet; (cd $T/base2 && nice blood build loeb.elab.main --release -o $T/loeb-base2 2>&1 | tail -1)
cp .build/loeb-aot $T/bin-aot; cp .build/loeb-elab $T/bin-stub
for f in Prelude Core; do for v in base2:$T/loeb-base2 stub:$T/bin-stub aot:$T/bin-aot; do ( python3 bench/elab/compare.py $L/src/lean/Init/$f.lean --strict --loeb-elab ${v#*:} 2>/dev/null | grep -v 'command_evidence_id\|_ms"' > $T/g-${v%%:*}-$f ) & done; wait; for v in stub aot; do cmp -s $T/g-base2-$f $T/g-$v-$f && echo "$f $v same as base" || echo "$f $v DIFFERS"; done; grep -A9 '"counts"' $T/g-aot-$f | grep -v ': 0' | tr -d ' \n'; echo; done
quiet; for v in $T/loeb-base2 $T/bin-stub $T/bin-aot; do echo "$v $(python3 runtime/live/check.py $v 2>&1 | tail -1 | cut -c1-200)"; done
bash $T/three.sh $T/bin-aot $T/m2 "1x 0" "Logic/Function/Basic"
bash $T/three.sh $T/bin-aot $T/m2 "1x" "Logic/Relation Data/List/Basic"
