cd "$HOME/loeb-work/replay/.build/both"
nice python3 bench/replay/all_run.py ../data/plan.json --engine replay --binary ../data/replay-unsafe --names ../data/unsafe-mods.txt --out ../data/unsafe-run --jobs 2 --commit "$(git rev-parse HEAD)"
echo "UNSAFE DONE"
