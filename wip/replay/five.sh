#!/bin/sh
# five.sh MODULE: one module with the normal build of the current base
cd "$HOME/loeb-work/replay/.build/data"
sh q.sh /usr/bin/time -l ./replay-newbase "$1" $(cat c3/search) > "deep5/$1.out" 2> "deep5/$1.err"
echo "$1 exit $?"
