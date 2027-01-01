cd ~/loeb-work/tmp-aot; . ~/loeb-work/aot-env.sh; python3 lie.py; date
cd /Users/junhoyeo/loeb-work/tmp-aot; . ~/loeb-work/aot-env.sh
G=ring1,normnum1,aesop1,normnum2,linarith1,omega1,grind2 python3 quick.py /Users/junhoyeo/loeb-work/tmp-aot/ub /Users/junhoyeo/loeb-work/tmp-aot/bin-ub:off /Users/junhoyeo/loeb-work/tmp-aot/bin-ux:off; date
G=grind1 python3 quick.py /Users/junhoyeo/loeb-work/tmp-aot/ub /Users/junhoyeo/loeb-work/tmp-aot/bin-ub:off /Users/junhoyeo/loeb-work/tmp-aot/bin-ux:off; date
python3 long.py /Users/junhoyeo/loeb-refs/mathlib4-v4.35.0/Mathlib/Logic/Function/Basic.lean /Users/junhoyeo/loeb-refs/mathlib4-v4.35.0/Mathlib/Logic/Relation.lean /Users/junhoyeo/loeb-refs/mathlib4-v4.35.0/Mathlib/Data/List/Basic.lean -- bin-ux bin-ux:off; date
