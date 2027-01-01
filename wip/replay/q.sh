#!/bin/sh
# q.sh COMMAND...: wait until QUIET is gone, then run the command with nice
while [ -e "$HOME/loeb-refs/QUIET" ]; do sleep 3; done
exec nice "$@" </dev/null
