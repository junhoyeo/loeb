cd /Users/junhoyeo/loeb-work/tmp-aot; . ~/loeb-work/aot-env.sh
python3 long.py /Users/junhoyeo/loeb-refs/mathlib4-v4.35.0/Mathlib/Logic/Function/Basic.lean /Users/junhoyeo/loeb-refs/mathlib4-v4.35.0/Mathlib/Logic/Relation.lean /Users/junhoyeo/loeb-refs/mathlib4-v4.35.0/Mathlib/Data/List/Basic.lean -- bin-vx bin-vx:off; date
python3 long.py /Users/junhoyeo/loeb-refs/mathlib4-v4.35.0/Mathlib/Logic/Relation.lean -- bin-vb bin-vx bin-vf; python3 norm.py "Logic-Relation.lean" bin-vb bin-vx bin-vf
python3 long.py /Users/junhoyeo/loeb-refs/mathlib4-v4.35.0/Mathlib/Logic/Function/Basic.lean /Users/junhoyeo/loeb-refs/mathlib4-v4.35.0/Mathlib/Logic/Relation.lean /Users/junhoyeo/loeb-refs/mathlib4-v4.35.0/Mathlib/Data/List/Basic.lean -- bin-vb bin-vb:off; date
G=ring1,normnum1,aesop1,normnum2,linarith1,omega1,grind2 python3 quick.py ~/loeb-work/aot /Users/junhoyeo/loeb-work/tmp-aot/bin-vb:off /Users/junhoyeo/loeb-work/tmp-aot/bin-vx:off; date
G=grind1 python3 quick.py ~/loeb-work/aot /Users/junhoyeo/loeb-work/tmp-aot/bin-vb:off /Users/junhoyeo/loeb-work/tmp-aot/bin-vx:off; date
