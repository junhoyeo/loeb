# sc.sh BIN TREE : session kernel against a fresh kernel on four files, in parallel
. ~/loeb-work/aot-env.sh; cd ~/loeb-work/tmp-aot; M=~/loeb-refs/mathlib4-v4.35.0/Mathlib; export LOEB_RUNTIME_DIR=$PWD/$2/runtime/compiled
one(){ sh q.sh nice ./$1 "$LEAN_PATH" $2 mathlib > $1-$3.log 2>&1; echo "$3 rc $?" >> $1-$3.log; }
one $1 lie/grind1y.lean g1 & one $1 lie/grind2y.lean g2 & one $1 $M/Logic/Function/Basic.lean fb & one $1 $M/Logic/Relation.lean re & wait
tail -n 5 $1-*.log | cut -c1-260
