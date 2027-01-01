#!/bin/sh
# continue the given processes when QUIET is gone
while [ -e "$HOME/loeb-refs/QUIET" ]; do sleep 5; done
kill -CONT "$@"
echo "continued $(date)"
