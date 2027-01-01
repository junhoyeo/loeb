cd ~/loeb-work/tmp-aot; . ~/loeb-work/aot-env.sh; T=$PWD; M=~/loeb-refs/mathlib4-v4.35.0/Mathlib
while pgrep -f "sh step6.sh" >/dev/null; do sleep 2; done
sh bld.sh ux bin-uxm 1
python3 long.py $M/Logic/Function/Basic.lean $M/Logic/Relation.lean $M/Data/List/Basic.lean $T/probe/Anon.lean -- bin-ux bin-uxm; date
ALL=1 python3 quick.py $T/ux $T/bin-ub $T/bin-ux $T/bin-uxm; date
