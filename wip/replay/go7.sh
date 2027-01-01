cd "$HOME/loeb-work/replay/.build/both"
export PATH="/Users/junhoyeo/.elan/toolchains/leanprover--lean4---v4.35.0/bin:$PATH"
nice python3 bench/replay/all_run.py ../data/plan.json --engine leanchecker --random 50 --part mathlib --binary "/Users/junhoyeo/.elan/toolchains/leanprover--lean4---v4.35.0/bin/leanchecker" --out ../data/leanchecker --jobs 2 --mib 8192 --commit v4.35.0
echo "LEANCHECKER DONE"
