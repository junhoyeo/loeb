#!/bin/sh
# gates.sh LOG=COMMIT ...: the gate on each commit, one after the other
for x in "$@"; do sh "$HOME/loeb-work/replay/.build/data/gate.sh" "${x#*=}" > "$HOME/loeb-work/replay/.build/data/${x%%=*}" 2>&1; done
