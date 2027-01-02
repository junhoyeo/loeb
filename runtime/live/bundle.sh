#!/bin/sh
# Compile the Lean side of the bridge into runtime/compiled. Run it from the root of the repository.
set -eu
d=$(mktemp -d)
trap 'rm -r "$d"' EXIT
cp runtime/convert_tactic_adapter.lean "$d/TacticAdapter.lean"
cp runtime/FileRuntime.lean "$d/FileRuntime.lean"
cp runtime/TacticWorker.lean "$d/TacticWorker.lean"
prefix=$(elan run leanprover/lean4:v4.35.0 lean --print-prefix)
cd "$d"
for m in TacticAdapter FileRuntime; do
    LEAN_PATH=$d elan run leanprover/lean4:v4.35.0 lean -o "$m.olean" -c "$m.c" "$m.lean"
done
LEAN_PATH=$d elan run leanprover/lean4:v4.35.0 lean -c TacticWorker.c TacticWorker.lean
elan run leanprover/lean4:v4.35.0 leanc -O2 -Wl,-rpath,"$prefix/lib/lean" -Wl,-rpath,"$prefix/lib" \
    -L"$prefix/lib/lean" TacticAdapter.c FileRuntime.c TacticWorker.c -o loeb-worker -lleanshared -lInit_shared
cp TacticAdapter.olean FileRuntime.olean loeb-worker "$OLDPWD/runtime/compiled/"
