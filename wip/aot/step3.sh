cd ~/loeb-work/tmp-aot; . ~/loeb-work/aot-env.sh; M=~/loeb-refs/mathlib4-v4.35.0/Mathlib
sh bld.sh vf bin-vf 0
for t in vx vb; do echo "== nonlinear $t"; (cd $t; sh ../q.sh env LEAN_ABORT_ON_NONLINEAR=1 nice blood test --engine native runtime/extern_host_probe_tests.blood 2>&1 | tail -4); done
python3 long.py probe/Anon.lean $M/Logic/Function/Basic.lean $M/Data/List/Basic.lean -- bin-vb bin-vx bin-vf
date
