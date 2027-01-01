#!/bin/sh
# Waits while `speed` measures, then runs the real blood.
while [ -e "$HOME/loeb-refs/QUIET" ]; do sleep 1; done
exec "$HOME/.blood/blood" "$@"
