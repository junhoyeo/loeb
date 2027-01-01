#!/bin/sh
# mem15.sh MODULE: counters with all steps, and the peak when no declaration may use more than 200,000
cd "$HOME/loeb-work/replay/.build/data"
for b in 100000000 200000; do sh q.sh /usr/bin/time -l ./replay-mem "$1" $(cat c3/search) --budget $b > "mem15/$1.$b.out" 2> "mem15/$1.$b.err"; done
