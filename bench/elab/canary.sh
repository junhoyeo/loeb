#!/bin/bash
# usage: canary.sh BASE.json     from the root of a checkout with .build/loeb-elab, MATHLIB and LEAN_PATH set; 14 GB
# Prints lost names and newly wrong types of fourteen library files; exit 1 for either, 2 if a file was not measured.
exec python3 "$(dirname "$0")/canary.py" "$@"
