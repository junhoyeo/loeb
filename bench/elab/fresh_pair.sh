#!/bin/bash
# Measure both fresh hundreds, then the 60 files of deriving, the six and the 80 on the checked-out revision, on a machine that sets MATHLIB and LEAN_PATH; 16 GB.
# usage: fresh_pair.sh FULL_REVISION     from the root; the harness may be newer than the revision, the driver may not
# Result: .build/pair-REV/{first,second,deriving,tuned}. The same command continues after a stop.
# With a list as second argument (alarms, deriving-60, ...), only bench/elab/library-LIST.json is measured.
set -euo pipefail
[[ ${1:-} =~ ^[0-9a-f]{40}$ ]] || { sed -n 2,6p "$0"; exit 2; }
rev=$1; b=$PWD/.build; d=$b/pair-${rev:0:7}; S="python3 bench/elab/full_survey.py"; mkdir -p "$d"
[ -x "$b/loeb-elab-pair-${rev:0:7}" ] || blood build loeb.elab.main --release -o "$b/loeb-elab-pair-${rev:0:7}"
sets=("first fresh-100" "second fresh-200" "deriving deriving-60" "tuned tuned-86")
[ -z "${2:-}" ] || sets=("$2 $2")
for k in "${sets[@]}"; do
    set -- $k
    [ -f "$d/$1/plan.json" ] || $S plan --mathlib "$MATHLIB" --out "$d/$1" --base "$rev" \
        --loeb-elab "$b/loeb-elab-pair-${rev:0:7}" --modules "bench/elab/library-$2.json" --part-size 100
    $S run --out "$d/$1" --part 0 --jobs 8 --memory 15 --file-memory 8 || $S run --out "$d/$1" --part 0 --jobs 8 --memory 15 --file-memory 8
    $S status --out "$d/$1"
done
