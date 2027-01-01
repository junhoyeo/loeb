#!/bin/sh
cd "$HOME/loeb-work/replay" || exit 1
until grep -q "PART mathlib DONE" .build/data/go2.log; do sleep 10; done
pass() { python3 bench/replay/all_run.py .build/data/plan.json --engine probe --binary .build/data/lean-probe --commit ae3023781c3d98d46e7770e4b4593fa683464648 --part $1 --jobs $2 --redo .build/data/full --out .build/data/probe; }
pass mathlib 1
echo "PROBE mathlib DONE"
until grep -q "PART lean DONE" .build/data/go2.log; do sleep 10; done
pass lean 3
echo "PROBE lean DONE"
