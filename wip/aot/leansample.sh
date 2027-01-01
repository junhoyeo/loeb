. ~/loeb-work/aot-env.sh; cd ~/loeb-refs/mathlib4-v4.35.0; quiet; LEANBIN=$(elan run leanprover/lean4:v4.35.0 lean --print-prefix)/bin/lean
for b in $*; do $LEANBIN ~/loeb-work/tmp-aot/big20/$b.lean > /tmp/ls.$b.out 2>&1 & P=$!; sleep 0.4; /usr/bin/sample $P 20 1 -mayDie -file ~/loeb-work/tmp-aot/big20/$b.sample >/dev/null 2>&1; wait $P; echo "$b exit $?"; done
