cd "$HOME/loeb-work/replay/.build/data"; mkdir -p steps
A=$(cat c3/search)
one() { while [ -e "$HOME/loeb-refs/QUIET" ]; do sleep 5; done; /usr/bin/time -l nice ./$1 $2 $A --budget 100000000 > steps/$2.out 2> steps/$2.err; }
( for m in $(sed -n 'p;n' fuel.txt) $(cat ell.txt); do one meas-steps $m; done ) &
( for m in $(sed -n 'n;p' fuel.txt); do one meas-steps $m; done; for m in Mathlib.CategoryTheory.Localization.Quadrifunctor Mathlib.Data.Int.Fib.Lemmas Mathlib.CategoryTheory.Triangulated.Triangulated Mathlib.RingTheory.Spectrum.Prime.ChevalleyComplexity Mathlib.Analysis.Complex.ExponentialBounds; do one meas-deep $m; done ) &
wait; echo "STEPS DONE"
