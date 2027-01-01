cd "$HOME/loeb-work/replay/.build/both"
until grep -q "UNSAFE DONE" ../data/go4.log; do sleep 10; done
R="nice python3 bench/replay/all_run.py ../data/plan.json --engine replay --binary ../data/replay-unsafe --commit 4e2f80d539ca952a48c06868d152a867c7600548"
$R --names ../data/redo.txt --out ../data/redo-run --jobs 2; echo "REDO DONE"
$R --names ../data/mem.txt --out ../data/mem-run --jobs 1 --mib 7168; echo "MEM DONE"
$R --names ../data/fuel.txt --out ../data/fuel-run --jobs 1 --mib 7168 --cpu 1200 --budget 100000000; echo "FUEL DONE"
