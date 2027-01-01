#!/bin/bash
# usage: check_canary.sh     from the root of a checkout with .build/loeb; MATHLIB set, lean in PATH
# Needs 14 GB and about 5 minutes on the server: 127 files, the largest takes 10.8 GB.
# Fails (1) when `loeb check` rejects a library file that it accepted or could not judge before; 2: run it again.
exec python3 "$(dirname "$0")/check_canary.py" "$@"
