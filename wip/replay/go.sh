#!/bin/sh
cd "$HOME/loeb-work/replay" || exit 1
export PATH="$HOME/.elan/bin:$PATH"
C=ae3023781c3d98d46e7770e4b4593fa683464648
B=.build/data/loeb-replay-olean
R="python3 bench/replay/all_run.py .build/data/plan.json --binary $B --commit $C --cpu 600 --mib 3072"
for part in mathlib lean; do
  $R --part $part --engine public --jobs 6 --out .build/data/public
  $R --part $part --engine replay --jobs 4 --redo .build/data/public --out .build/data/full
  echo "PART $part DONE"
done
