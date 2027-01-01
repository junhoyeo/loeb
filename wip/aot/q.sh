#!/bin/sh
# q.sh CMD.. : wait for QUIET to go, then run
while [ -e ~/loeb-refs/QUIET ]; do sleep 1; done
exec "$@"
