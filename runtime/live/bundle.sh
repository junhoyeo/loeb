#!/bin/sh
# Compile the Lean side of the bridge into runtime/compiled. Run it from the root of the repository.
set -eu
d=$(mktemp -d)
trap 'rm -r "$d"' EXIT
cp runtime/convert_tactic_adapter.lean "$d/TacticAdapter.lean"
cp runtime/FileRuntime.lean "$d/FileRuntime.lean"
cd "$d"
for m in TacticAdapter FileRuntime; do
    LEAN_PATH=$d elan run leanprover/lean4:v4.35.0 lean -o "$m.olean" "$m.lean"
done
cp TacticAdapter.olean FileRuntime.olean "$OLDPWD/runtime/compiled/"
