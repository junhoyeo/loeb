#!/bin/bash
# usage: check_canary.sh     from the root of a checkout with .build/loeb; MATHLIB set, lean in PATH
# Fails (1) when `loeb check` rejects a library file that it accepted or could not judge before; 2: run it again.
exec python3 "$(dirname "$0")/check_canary.py" "$@"
