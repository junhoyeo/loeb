#!/bin/sh
# gate.sh COMMIT: make verify and make hostile on a clean checkout. Waits for QUIET between stages.
cd "$HOME/loeb-work/replay" || exit 1
export ELAN_HOME="$HOME/loeb-work/replay/.build/elan"
export PATH="$HOME/.blood:$HOME/.elan/bin:$PATH"
G=.build/gate
[ -d $G ] || git worktree add -q --detach $G "$1"
quiet() { while [ -e "$HOME/loeb-refs/QUIET" ]; do sleep 5; done; }
stage() { quiet; echo "STAGE $(date +%T) $*"; nice "$@"; }
cd $G && git checkout -q --detach "$1" && stage make verify && stage make hostile && stage "$HOME/.elan/bin/elan" run leanprover/lean4:v4.35.0 lean bench/safety/Safety.lean && echo "GATE OK $1" || echo "GATE FAILED $1"
