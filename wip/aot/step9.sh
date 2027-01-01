cd ~/loeb-work/tmp-aot; . ~/loeb-work/aot-env.sh; M=~/loeb-refs/mathlib4-v4.35.0/Mathlib
while pgrep -f "aot_build.sh loeb.elab.main" >/dev/null; do sleep 1; done; sh q.sh true
python3 long.py $M/Logic/Function/Basic.lean $M/Logic/Relation.lean $M/Data/List/Basic.lean -- bin-ud bin-uy bin-uy:off; date
