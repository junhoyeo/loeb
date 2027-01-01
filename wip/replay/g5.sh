#!/bin/sh
# the gate on the merge with the moved base, after the gates that run now
D="$HOME/loeb-work/replay/.build/data"
while kill -0 53315 2>/dev/null; do sleep 5; done
sh "$D/gate.sh" "$1" > "$D/g5.log" 2>&1
