cd "$HOME/loeb-work/replay/.build/both"
nice python3 bench/replay/all_run.py ../data/plan.json --engine replay --binary ../data/replay-steps --names ../data/by-cost.txt --out ../data/steps-run --jobs 4 --mib 5120 --cpu 1200 --budget 100000000 --commit 4e2f80d+steps
echo "STEPS-RUN DONE"
