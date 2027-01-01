#!/bin/sh
# ctx.sh MODULE: the steps of the adjunction when this module is the import
cd "$HOME/loeb-work/replay/.build/data"
r=$(sh q.sh ./loeb-steps check "ctx2/a_$(echo $1 | tr . _).lean" $(cat c3/search) 2>&1 | tail -2 | tr '\n' ' ' | cut -c1-200)
echo "$1 | $r"
