#!/bin/bash
# Build the driver and survey the 80 frozen files in parallel, on a machine that sets MATHLIB and LEAN_PATH.
# usage: library_server.sh FULL_REVISION        from the root of a checkout of that revision; 16 GB
# Result: .build/library-REV/ and .build/library-REV.md. Lean's references stay in .build/reference.
set -euo pipefail
[[ ${1:-} =~ ^[0-9a-f]{40}$ ]] || { sed -n 2,4p "$0"; exit 2; }
rev=$1; n=${rev:0:7}; b=$PWD/.build; mkdir -p "$b"
SECONDS=0
blood build loeb.elab.main --release -o "$b/loeb-elab-$n"
echo "build: $SECONDS s"
python3 bench/elab/library.py --base "$rev" --loeb-elab "$b/loeb-elab-$n" --mathlib "$MATHLIB" \
    --out "$b/library-$n" --cache "$b/reference" --jobs 8 --memory 15 --limit 900 --report "$b/library-$n.md"
echo "build and survey: $SECONDS s"
du -sh "$b/reference"
