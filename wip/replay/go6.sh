cd "$HOME/loeb-work/replay/.build/both"
nice python3 bench/replay/all_run.py ../data/plan.json --engine leanchecker --random 50 --part mathlib --binary "$HOME/.elan/toolchains/leanprover--lean4---v4.35.0/bin/leanchecker" --out ../data/leanchecker --jobs 2 --mib 8192 --commit v4.35.0
echo "LEANCHECKER DONE"
until grep -q "FUEL DONE" ../data/go5.log; do sleep 10; done
nice python3 bench/replay/all_run.py ../data/plan.json --engine replay --binary ../data/replay-unsafe --commit 4e2f80d539ca952a48c06868d152a867c7600548 --names ../data/ell.txt --out ../data/fuel-run --jobs 1 --mib 7168 --cpu 1200 --budget 100000000
echo "ELL DONE"
