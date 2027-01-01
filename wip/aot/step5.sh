cd /Users/junhoyeo/loeb-work/tmp-aot; . ~/loeb-work/aot-env.sh
for t in ub ux; do echo "== $t"; sh bld.sh $t bin-$t 0; done
for t in ub ux; do echo "== nonlinear $t"; (cd $t; rm -f runtime/x; sh ../q.sh env LEAN_ABORT_ON_NONLINEAR=1 nice blood test --engine native --timeout 180 runtime/extern_host_probe_tests.blood 2>&1 | tail -1); done
python3 long.py /Users/junhoyeo/loeb-refs/mathlib4-v4.35.0/Mathlib/Logic/Function/Basic.lean /Users/junhoyeo/loeb-refs/mathlib4-v4.35.0/Mathlib/Logic/Relation.lean /Users/junhoyeo/loeb-refs/mathlib4-v4.35.0/Mathlib/Data/List/Basic.lean /Users/junhoyeo/loeb-work/tmp-aot/probe/Anon.lean -- bin-ub bin-ux; python3 norm.py "Function-Basic.lean Logic-Relation.lean List-Basic.lean probe-Anon.lean" bin-ub bin-ux; date
export G=ring1,normnum1,aesop1,normnum2,linarith1,omega1,grind2,grind1
python3 quick.py /Users/junhoyeo/loeb-work/tmp-aot/ub /Users/junhoyeo/loeb-work/tmp-aot/bin-ub /Users/junhoyeo/loeb-work/tmp-aot/bin-ux; date
python3 quick.py /Users/junhoyeo/loeb-work/tmp-aot/ub /Users/junhoyeo/loeb-work/tmp-aot/bin-ux /Users/junhoyeo/loeb-work/tmp-aot/bin-ub; date
